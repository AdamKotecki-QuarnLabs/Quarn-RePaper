"""Wide candidate reranking with independent seam extrapolation and grid phase; no keys."""
import argparse,csv,hashlib,json,time
from pathlib import Path
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from PIL import Image
from paper_s09d import ranking
from search_s10am import physical_order
from evaluate_s10al import verify
WIDTH=200; NEXT=12

def extract(a,right,period):
 m=a[:,:,3]>=128;h,w=m.shape;v=m.sum(1)>25;edge=w-1-m[:,::-1].argmax(1) if right else m.argmax(1);y=np.arange(h)[:,None];x=(edge[:,None]+(-1 if right else 1)*np.arange(2,10)[None,:]).clip(0,w-1);g=a[y,x,1].astype('f');q=np.clip((165-g)/125,0,1)*m[y,x];near=q[:,:3].mean(1);far=q[:,3:].mean(1);ex=smooth(np.clip(1.6*near-.6*far,0,1),.8);grad=np.gradient(ex);ex*=v;grad*=v
 # Blue-red contrast on interior, not at cut edge. Exclude dark ink from line estimate.
 core=m.copy();core[:,:int(w*.2)]=False;core[:,int(w*.8):]=False;core&=a[:,:,1]>100;row=((a[:,:,2].astype('f')-a[:,:,0])*core).sum(1)/np.maximum(1,core.sum(1));line=np.clip(row-smooth(row,12)-1.5,0,None);p=(line*np.exp(2j*np.pi*np.arange(h)/period)).sum();conf=min(1.,line.sum()/max(h*1.5,1.))*abs(p)/max(1e-8,line.sum());phase=p/max(1e-8,abs(p));return (v,ex,grad),phase,conf

def phase_score(pa,pb,ca,cb,lag,period):
 return .5+.5*np.sqrt(ca*cb)*np.real(pa*np.conj(pb*np.exp(2j*np.pi*lag/period)))

def seam(a,b,ii,jj,lags,length,min_rows):
 # vectorized over placement hypotheses; use only overlapping valid paper rows
 n=len(ii);H=a.shape[-1];t=np.arange(min(H,int(length[ii[0]])))[None,:];u=t-lags[:,None];uclip=np.clip(u,0,H-1);left=a[ii[0],:,:t.shape[1]][None,:,:]
 # b shape [hypothesis, channel, row]
 right=b[jj[:,None,None],np.arange(3)[None,:,None],uclip[:,None,:]];ok=(left[:,0]>0)&(right[:,0]>0)&(u>=0)&(u<length[jj,None]);cnt=ok.sum(1)
 x=left[:,1]*ok;y=right[:,1]*ok;den=(x*x+y*y).sum(1);dice=2*(x*y).sum(1)/np.maximum(den,1e-6);g=left[:,2]*ok;h=right[:,2]*ok;gd=(g*g+h*h).sum(1);grad=np.clip(2*(g*h).sum(1)/np.maximum(gd,1e-6),-1,1);confidence=np.clip(den/8,0,1);score=.5+confidence*(.75*dice+.25*(grad+1)/2-.5);return np.where(cnt>=min_rows,score,0),cnt

def diverse(opts,k):
 seen=set();res=[]
 for q in sorted(opts,key=lambda x:(-x['score'],x['j'],x['lag'])):
  if q['j']//2 not in seen:res.append(q);seen.add(q['j']//2)
  if len(res)==k:break
 return res

def context(root,opts,local,phase,conf,length,period,min_rows):
 res=[]
 for a in opts:
  j=a['j'];l=a['lag'];best=None
  for b in local[j][:NEXT]:
   k=b['j'];m=b['lag'];v=l+m
   if k//2 in (root//2,j//2):continue
   overlap=max(0,min(length[root],l+length[j],v+length[k])-max(0,l,v))
   if overlap<min_rows/2:continue
   # First-to-third independent phase in global coordinates, not another local edge sum.
   g=float(phase_score(phase[root],phase[k],conf[root],conf[k],v,period));support=.5*b['score']+.5*g;s=.70*a['score']+.30*support
   if best is None or s>best['score']:best=dict(a,score=s,k=k,lag2=m,overlap=int(overlap),global_grid=g)
  if best is None:best=dict(a,score=.70*a['score']+.15,k=None,lag2=None,overlap=0,global_grid=None)
  res.append(best)
 return diverse(res,3)

def run(folder,mat,out,scale,period,min_rows):
 start=time.monotonic();verify(mat,'matrix.sha256');out.mkdir(exist_ok=True,parents=True);z=np.load(mat/'matrix.npz');ids=list(z['ids']);S=z['S'];D=z['D'];rank=ranking(S[:,:,0]);rows={r['id']:r for r in csv.DictReader((folder/'pieces.csv').open())};imgs=[]
 for id in ids:
  f=folder/'pieces'/f'{id}.png';assert hashlib.sha256(f.read_bytes()).hexdigest()==rows[id]['sha256'];a=np.asarray(Image.open(f));
  if scale!=1:a=cv2.resize(a,(max(1,round(a.shape[1]*scale)),max(1,round(a.shape[0]*scale))),interpolation=cv2.INTER_AREA)
  imgs.extend((a,a[::-1,::-1].copy()))
 length=np.array([len(a) for a in imgs]);n=len(imgs);H=max(length);L=np.zeros((n,3,H),'f');R=L.copy();phase=np.zeros(n,'complex64');conf=np.zeros(n,'f')
 for i,a in enumerate(imgs):
  l,phase[i],conf[i]=extract(a,False,period);r,_,_=extract(a,True,period);L[i,:,:len(a)]=l;R[i,:,:len(a)]=r
 modes=['baseline','ink','grid','combined'];P={m:[] for m in modes};best_all=[];coverage=[];count=0
 for i in range(n):
  js=physical_order(rank[i],i)[:WIDTH];t=np.array([k for j in js for k in (j,j^1)],int);p=np.repeat(np.arange(len(js))+1,2)
  if not len(t):
   coverage.append([]);best_all.append([]);[P[m].append([]) for m in modes];continue
  # all five frozen lags, deduplicate orientation+lag for fair counts
  jj=np.repeat(t,5);pp=np.repeat(p,5);peak=np.tile(np.arange(5),len(t));valid=np.isfinite(S[i,jj,peak]);jj=jj[valid];pp=pp[valid];peak=peak[valid];lags=np.rint(D[i,jj,peak]*scale).astype(int);_,idx=np.unique(np.stack((jj,lags),1),axis=0,return_index=True);idx.sort();jj=jj[idx];pp=pp[idx];peak=peak[idx];lags=lags[idx];count+=len(jj)
  # Prior anchored to original reciprocal rank, with modest displacement penalty for alternate peaks.
  high=rank[i,js[0]];low=rank[i,js[-1]];base=np.clip((rank[i,jj]-low)/max(.001,high-low),0,1);base=np.clip(base-.10*(peak>0),0,1)
  ink=np.empty(len(jj));overlap=np.empty(len(jj),int)
  for l in range(0,len(jj),256):
   q=slice(l,l+256);ink[q],overlap[q]=seam(R,L,np.full(len(jj[q]),i),jj[q],lags[q],length,min_rows)
  grid=phase_score(phase[i],phase[jj],conf[i],conf[jj],lags,period);scores={'baseline':base,'ink':.40*base+.60*ink,'grid':.40*base+.60*grid,'combined':.35*base+.45*ink+.20*grid}
  opts=[dict(j=int(j),lag=int(l),rank=int(p),ink=float(a),grid=float(b),base=float(c),overlap=int(o)) for j,l,p,a,b,c,o in zip(jj,lags,pp,ink,grid,base,overlap)]
  coverage.append([[int(j),int(l)] for j,l in zip(jj,lags)])
  for m in modes:
   v=[dict(q,score=float(s)) for q,s in zip(opts,scores[m])];r=diverse(v,WIDTH if m=='combined' else 12);P[m].append(r[:12]);
   if m=='combined':best_all.append(r)
  # exactly replay old top200 single variant for baseline, not prior re-scoring
  P['baseline'][-1]=[dict(j=int(j),lag=int(round(D[i,j,0]*scale)),rank=k,score=float(rank[i,j])) for k,j in enumerate(js[:12],1)]
  if i%100==0:print('pairs',i,round(time.monotonic()-start,1),flush=True)
 P['context']=[context(i,opts,best_all,phase,conf,length,period,min_rows) for i,opts in enumerate(best_all)]
 obj=dict(ids=[str(v) for v in ids],scale=scale,period=period,min_rows=min_rows,count=count,elapsed=time.monotonic()-start,roots=n,coverage=coverage,predictions=P);f=out/'predictions.json';f.write_text(json.dumps(obj,separators=(',',':'))+'\n');(out/'predictions.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  predictions.json\n');print('done',count,obj['elapsed'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('mat',type=Path);p.add_argument('out',type=Path);p.add_argument('scale',type=float);p.add_argument('period',type=float);p.add_argument('min_rows',type=int);a=p.parse_args();run(a.folder,a.mat,a.out,a.scale,a.period,a.min_rows)
