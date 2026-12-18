"""Self-supervised seam discriminator. Real reference IDs are excluded from training; labels from within-piece cuts only."""
import argparse,csv,hashlib,json,time,random
from pathlib import Path
import cv2,numpy as np,torch
from torch import nn
from scipy.ndimage import gaussian_filter1d as smooth
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
from PIL import Image
from evaluate_s10al import verify
from paper_s09d import ranking
from search_s10am import physical_order
from rerank_s10ao import diverse
SEED=817;FEATURES=14

def extract(a,right):
 m=a[:,:,3]>=128;h,w=m.shape;v=m.sum(1)>=8;edge=w-1-m[:,::-1].argmax(1) if right else m.argmax(1);y=np.arange(h)[:,None];x=(edge[:,None]+(-1 if right else 1)*np.arange(1,9)[None,:]).clip(0,w-1);mask=m[y,x];g=a[y,x,1].astype('f');q=np.clip((165-g)/125,0,1)*mask;near=q[:,:3].sum(1)/np.maximum(1,mask[:,:3].sum(1));far=q[:,3:].sum(1)/np.maximum(1,mask[:,3:].sum(1));ex=smooth(np.clip(1.6*near-.6*far,0,1),.8);grad=np.gradient(ex);blue=(a[y,x,2].astype('f')-a[y,x,0])*mask*(g>115);blue=blue.sum(1)/np.maximum(1,(mask*(g>115)).sum(1));line=np.clip((blue-smooth(blue,10))/60,-1,1);return np.stack([v,near*v,far*v,ex*v,grad*v,line*v]).astype('f')

def feat(a,b,jj,lags,length,min_rows=25):
 # a: [6, root height]; b [N,6,max height]
 n=len(jj);H=b.shape[-1];t=np.arange(a.shape[-1])[None,:];u=t-lags[:,None];r=b[jj[:,None,None],np.arange(6)[None,:,None],np.clip(u,0,H-1)[:,None,:]];ok=(a[0][None,:]>0)&(r[:,0]>0)&(u>=0)&(u<length[jj,None]);cnt=ok.sum(1);den=np.maximum(cnt,1);x=a[None,1:]*ok[:,None,:];y=r[:,1:]*ok[:,None,:]
 def dice(x,y):return 2*(x*y).sum(1)/np.maximum(1e-5,(x*x+y*y).sum(1))
 def avg(x):return x.sum(1)/den
 f=[dice(x[:,0],y[:,0]),dice(x[:,1],y[:,1]),dice(x[:,2],y[:,2]),dice(x[:,3],y[:,3]),dice(x[:,4],y[:,4]),avg(np.abs(x[:,2]-y[:,2])),avg(np.abs(x[:,0]-y[:,0])),avg(np.abs(x[:,4]-y[:,4])),np.minimum(avg(x[:,2]),avg(y[:,2])),np.maximum(avg(x[:,2]),avg(y[:,2])),np.minimum(avg(np.abs(x[:,3])),avg(np.abs(y[:,3]))),np.minimum(avg(np.abs(x[:,4])),avg(np.abs(y[:,4]))),dice(x[:,0],y[:,1]),dice(x[:,1],y[:,0])];return np.stack(f,1).astype('f'),cnt>=min_rows

def load_images(folder,scale):
 for r in csv.DictReader((folder/'pieces.csv').open()):
  if int(r['review']):continue
  f=folder/'pieces'/f"{r['id']}.png";assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];a=np.asarray(Image.open(f));
  if scale!=1:a=cv2.resize(a,(max(1,round(a.shape[1]*scale)),max(1,round(a.shape[0]*scale))),interpolation=cv2.INTER_AREA)
  yield r['id'],a

def split_for(id):
 k=int(hashlib.sha256((str(SEED)+id).encode()).hexdigest()[:8],16)%100;return 'train' if k<70 else 'val' if k<85 else 'test'

def pad(rows):
 lens=np.array([v.shape[-1] for v in rows]);a=np.zeros((len(rows),6,int(lens.max())),'f');
 for i,v in enumerate(rows):a[i,:,:lens[i]]=v
 return a,lens

def train(p2,k2,p3,k3,out):
 torch.set_num_threads(2);torch.manual_seed(SEED);rng=np.random.default_rng(SEED);out.mkdir(exist_ok=True,parents=True);data={s:[] for s in ('train','val','test')};locked=[]
 for folder,keydir,scale,period in [(p2,k2,.5,66),(p3,k3,1.,99)]:
  verify(keydir,'key.sha256');key=json.loads((keydir/'key.json').read_text());exclude={r[k] for r in key for k in ('src','dst')};locked.extend(sorted(exclude));groups={s:[] for s in data}
  for id,a in load_images(folder,scale):
   if id in exclude or a.shape[1]<27 or a.shape[0]<90:continue
   h,w=a.shape[:2];s=split_for(id)
   for _ in range(2):
    if rng.random()<.5:a=a[::-1,::-1].copy()
    x=int(rng.integers(max(11,int(w*.35)),min(w-10,max(12,int(w*.65)))+1));gap=int(rng.integers(0,3));left=a[:,:x];right=a[:,x+gap:];
    if right.shape[1]<8:continue
    l=extract(left,True);r=extract(right,False)
    if (l[0]*r[0]).sum()<65 or max(l[2].sum(),r[2].sum())<1:continue
    groups[s].append((id,l,r))
  for s,g in groups.items():
   if not g:continue
   B,lens=pad([r for _,_,r in g]);dens=np.array([r[2].mean() for _,_,r in g]);order=np.argsort(dens);positions=np.empty(len(g),int);positions[order]=np.arange(len(g));xrows=[];labels=[];kinds=[]
   for i,(id,a,r) in enumerate(g):
    # Positive same cut with small alignment noise; hard negative from same cut at grid period or wrong shift.
    lag=int(rng.integers(-2,3));neg=int(rng.choice([-1,1])*rng.integers(12,40));shift=int(rng.choice([-1,1])*period);near=order[max(0,positions[i]-30):positions[i]+31];near=[j for j in near if g[j][0]!=id];
    if not near:continue
    j=int(rng.choice(near));j2=int(rng.choice(near));jjs=np.array([i,i,i,j,j2]);lags=np.array([lag,neg,shift,int(rng.integers(-10,11)),int(rng.integers(-period//2,period//2+1))]);f,ok=feat(a,B,jjs,lags,lens,45)
    if not ok[0]:continue
    for z,label,kind in zip(range(5),[1,0,0,0,0],['positive','shift','period','other_near','other_phase']):
     if ok[z]:data[s].append((id,f[z],label,kind))
   print(folder,s,'cuts',len(g),'examples',len(data[s]),flush=True)
 arrays={s:(np.stack([v[1] for v in a]),np.array([v[2] for v in a],dtype='f'),np.array([v[0] for v in a]),np.array([v[3] for v in a])) for s,a in data.items()};mu=arrays['train'][0].mean(0);sd=np.maximum(arrays['train'][0].std(0),.005);model=nn.Sequential(nn.Linear(FEATURES,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1));opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.001);x=torch.from_numpy((arrays['train'][0]-mu)/sd);y=torch.from_numpy(arrays['train'][1]);loss=nn.BCEWithLogitsLoss(pos_weight=torch.tensor((len(y)-y.sum())/y.sum()));best=-1;history=[];weights=None
 for ep in range(25):
  model.train()
  for q in torch.randperm(len(y)).split(256):
   opt.zero_grad();l=loss(model(x[q]).flatten(),y[q]);l.backward();opt.step()
  model.eval()
  with torch.no_grad():v=model(torch.from_numpy((arrays['val'][0]-mu)/sd)).flatten().numpy();auc=roc_auc_score(arrays['val'][1],v)
  history.append(float(auc));
  if auc>best:best=auc;weights={k:v.detach().clone() for k,v in model.state_dict().items()};best_epoch=ep+1
 model.load_state_dict(weights);model.eval();res={}
 for s,(x,y,ids,kinds) in arrays.items():
  with torch.no_grad():v=model(torch.from_numpy((x-mu)/sd)).flatten().numpy()
  res[s]=dict(n=len(y),positive=int(y.sum()),pieces=len(set(ids)),auc=float(roc_auc_score(y,v)),balanced_accuracy=float(balanced_accuracy_score(y,v>0)),by_kind={k:dict(n=int((kinds==k).sum()),accuracy=float(((v[kinds==k]>0)==y[kinds==k]).mean())) for k in np.unique(kinds)})
  np.savez_compressed(out/f'{s}.npz',x=x,y=y,ids=ids,kinds=kinds)
 m=dict(mu=mu.tolist(),sd=sd.tolist(),weights={k:v.tolist() for k,v in weights.items()},history=history,best_epoch=best_epoch,exclude=sorted(set(locked)),metrics=res);f=out/'model.json';f.write_text(json.dumps(m,indent=2)+'\n');(out/'model.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  model.json\n');print(res,flush=True)

def infer(X,m):
 x=(X-np.array(m['mu'],'f'))/np.array(m['sd'],'f');w=m['weights']
 for k in ('0','2','4'):
  x=x@np.array(w[k+'.weight'],'f').T+np.array(w[k+'.bias'],'f');
  if k!='4':x=np.maximum(x,0)
 return (1/(1+np.exp(-np.clip(x[:,0],-40,40))))

def rerank(folder,mat,modeldir,out,scale,min_rows):
 start=time.monotonic();verify(mat,'matrix.sha256');verify(modeldir,'model.sha256');m=json.loads((modeldir/'model.json').read_text());z=np.load(mat/'matrix.npz');ids=list(z['ids']);S=z['S'];D=z['D'];rank=ranking(S[:,:,0]);imgs=dict(load_images(folder,scale));a=[];b=[]
 for id in ids:
  v=imgs[id];a.extend((extract(v,True),extract(v[::-1,::-1].copy(),True)));b.extend((extract(v,False),extract(v[::-1,::-1].copy(),False)))
 R,lens=pad(a);L,length=pad(b);pred={k:[] for k in ('baseline','model','blend')};count=0
 for i in range(len(rank)):
  js=physical_order(rank[i],i)[:200]
  if not js:
   for k in pred:pred[k].append([])
   continue
  t=np.array([k for j in js for k in (j,j^1)],int);p=np.repeat(np.arange(len(js))+1,2);jj=np.repeat(t,5);pp=np.repeat(p,5);peak=np.tile(np.arange(5),len(t));valid=np.isfinite(S[i,jj,peak]);jj=jj[valid];pp=pp[valid];peak=peak[valid];lags=np.rint(D[i,jj,peak]*scale).astype(int);_,idx=np.unique(np.stack((jj,lags),1),axis=0,return_index=True);idx.sort();jj=jj[idx];pp=pp[idx];peak=peak[idx];lags=lags[idx];count+=len(jj);high=rank[i,js[0]];low=rank[i,js[-1]];base=np.clip((rank[i,jj]-low)/max(.001,high-low)-.10*(peak>0),0,1);scores=np.empty(len(jj),'f')
  for k in range(0,len(jj),256):
   q=slice(k,k+256);f,ok=feat(R[i,:,:lens[i]],L,jj[q],lags[q],length,min_rows);scores[q]=np.where(ok,infer(f,m),0)
  pred['baseline'].append([dict(j=int(j),lag=int(round(D[i,j,0]*scale)),score=float(rank[i,j])) for j in js[:12]])
  for mode,v in [('model',scores),('blend',.35*base+.65*scores)]:
   ix=np.argsort(-v,kind='stable');o=[];seen=set()
   for k in ix:
    if jj[k]//2 in seen:continue
    seen.add(jj[k]//2);o.append(dict(j=int(jj[k]),lag=int(lags[k]),score=float(v[k]),rank=int(pp[k])))
    if len(o)==12:break
   pred[mode].append(o)
  if i%100==0:print(i,round(time.monotonic()-start,1),flush=True)
 out.mkdir(exist_ok=True,parents=True);f=out/'predictions.json';f.write_text(json.dumps(dict(ids=[str(x) for x in ids],scale=scale,count=count,elapsed=time.monotonic()-start,predictions=pred),separators=(',',':'))+'\n');(out/'predictions.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  predictions.json\n');print('done',count,time.monotonic()-start,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('paths',nargs='+');a=p.parse_args();v=a.paths
 if a.action=='train':train(*map(Path,v))
 else:rerank(*map(Path,v[:4]),float(v[4]),int(v[5]))
