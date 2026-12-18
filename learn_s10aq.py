"""Synthetic retrieval training with known hard negatives and frozen real reranking. No real pair labels in fitting."""
import argparse,hashlib,json,time
from pathlib import Path
import cv2,numpy as np,torch
from torch import nn
from learn_s10ap import extract,feat,load_images,split_for,pad,FEATURES
from evaluate_s10al import verify
from paper_s09d import ranking
from search_s10am import physical_order
SEED=926; WIDTH=200; HARD=31

def logit(X,m):
 x=(X-np.array(m['mu'],'f'))/np.array(m['sd'],'f');w=m['weights']
 for k in ('0','2','4'):
  x=x@np.array(w[k+'.weight'],'f').T+np.array(w[k+'.bias'],'f');
  if k!='4':x=np.maximum(x,0)
 return x[:,0]
def sigmoid(x):return 1/(1+np.exp(-np.clip(x,-40,40)))
def relative_logit(x,ok):
 a=x[ok];z=np.zeros(len(x),'f')
 if len(a):
  med=np.median(a);iqr=np.percentile(a,75)-np.percentile(a,25);z[ok]=sigmoid((a-med)/max(iqr/1.349,.1))
 return z

def damage(a,right,rng):
 """Independent shallow losses along the new edge and mild ink contrast variability."""
 a=a.copy();h,w=a.shape[:2];noise=rng.integers(0,4,size=(h+11)//12);noise=np.repeat(noise,12)[:h];depth=np.rint(np.convolve(noise,np.ones(5)/5,mode='same')).astype(int);xx=np.arange(w)[None,:];loss=xx>=w-depth[:,None] if right else xx<depth[:,None];a[:,:,3][loss]=0
 # Contrast perturbation on paper/ink; preserve mask. No change to vertical alignment.
 rgb=a[:,:,:3].astype('f');gain=float(rng.uniform(.82,1.10));bias=float(rng.uniform(-7,7));a[:,:,:3]=np.clip(180+(rgb-180)*gain+bias,0,255).astype('uint8');return a

def build(p2,p3,old,out):
 rng=np.random.default_rng(SEED);locked=set(old['exclude']);data={s:[] for s in ('train','val','test')};meta={s:[] for s in data}
 for folder,scale,period in [(p2,.5,66),(p3,1.,99)]:
  groups={s:[] for s in data}
  for id,a in load_images(folder,scale):
   if id in locked or a.shape[1]<27 or a.shape[0]<90:continue
   h,w=a.shape[:2];s=split_for(id)
   # One cut per physical ID gives a single true target per retrieval group.
   if rng.random()<.5:a=a[::-1,::-1].copy()
   x=int(rng.integers(max(11,int(w*.35)),min(w-10,max(12,int(w*.65)))+1));gap=int(rng.integers(0,4));left=a[:,:x];right=a[:,x+gap:]
   if right.shape[1]<8:continue
   l=extract(damage(left,True,rng),True);r=extract(damage(right,False,rng),False)
   if (l[0]*r[0]).sum()<65 or max(l[2].sum(),r[2].sum())<1:continue
   groups[s].append((id,l,r))
  for s,g in groups.items():
   if len(g)<3:continue
   B,lens=pad([r for _,_,r in g]);dens=np.array([r[2].mean() for _,_,r in g]);
   for i,(id,a,r) in enumerate(g):
    # Known true cut and two wrong shifts. The remaining decoys differ by physical ID.
    candidates=np.argsort(np.abs(dens-dens[i]),kind='stable');candidates=candidates[candidates!=i];near=candidates[:min(99,len(candidates))];others=np.setdiff1d(candidates,near);other=rng.choice(others,size=min(98,len(others)),replace=False) if len(others) else np.array([],int);decoys=np.r_[near,other];
    # If split < 198 pieces, use distinct shift hypotheses from the same wrong ID to fill the pool.
    needed=197-len(decoys)
    if needed>0:decoys=np.r_[decoys,rng.choice(candidates,needed,replace=needed>len(candidates))]
    jj=np.r_[i,i,i,decoys[:197]].astype(int);lags=np.r_[rng.integers(-2,3),rng.choice([-1,1])*rng.integers(12,40),rng.choice([-1,1])*period,rng.integers(-period//2,period//2+1,size=197)].astype(int);f,ok=feat(a,B,jj,lags,lens,45)
    if not ok[0]:continue
    # Deduplicate (candidate ID, lag), do not label near shifts of the true cut negative.
    keep=np.ones(len(jj),bool);seen=set()
    for k,(j,l) in enumerate(zip(jj,lags)):
     pair=(int(j),int(l));keep[k]=pair not in seen;seen.add(pair)
    ok&=keep
    if ok.sum()<HARD+1:continue
    data[s].append((f,ok));meta[s].append(id)
   print(folder.name,s,len(g),len(data[s]),flush=True)
 out.mkdir(exist_ok=True,parents=True)
 result={}
 for s,rows in data.items():
  X=np.stack([f for f,ok in rows]);mask=np.stack([ok for f,ok in rows]);ids=np.array(meta[s]);np.savez_compressed(out/f'{s}.npz',x=X,mask=mask,ids=ids);result[s]=(X,mask,ids)
 return result

def retrieval(scores,mask):
 # column zero is the true cut; invalid hypotheses do not compete.
 v=np.where(mask,scores,-np.inf);r=1+(v[:,1:]>=v[:,0,None]).sum(1);return dict(n=len(r),top1=int((r<=1).sum()),top3=int((r<=3).sum()),top12=int((r<=12).sum()),mrr=float(np.mean(1/r)),median_rank=float(np.median(r)),mean_valid=float(mask.sum(1).mean()))

def train(p2,p3,prev,out):
 torch.set_num_threads(2);torch.manual_seed(SEED);verify(prev,'model.sha256');old=json.loads((prev/'model.json').read_text());data=build(p2,p3,old,out);X,M,I=data['train'];Z=logit(X.reshape(-1,FEATURES),old).reshape(M.shape);idx=np.argsort(-np.where(M[:,1:],Z[:,1:],-np.inf),axis=1,kind='stable')[:,:HARD]+1;idx=np.c_[np.zeros(len(idx),int),idx];H=X[np.arange(len(X))[:,None],idx];assert M[np.arange(len(X))[:,None],idx].all();mu=H.reshape(-1,FEATURES).mean(0);sd=np.maximum(H.reshape(-1,FEATURES).std(0),.005);model=nn.Sequential(nn.Linear(FEATURES,32),nn.ReLU(),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1));optimizer=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.001);loss=nn.CrossEntropyLoss();x=torch.from_numpy((H-mu)/sd);v,m,_=data['val'];vx=torch.from_numpy((v-mu)/sd);hist=[];best=-1;weights=None
 for ep in range(35):
  model.train()
  for q in torch.randperm(len(x)).split(64):
   optimizer.zero_grad();s=model(x[q]).squeeze(-1);l=loss(s,torch.zeros(len(q),dtype=torch.long));l.backward();optimizer.step()
  model.eval()
  with torch.no_grad():s=model(vx).squeeze(-1).numpy();r=retrieval(s,m);hist.append(r)
  if r['mrr']>best:best=r['mrr'];weights={k:v.detach().clone() for k,v in model.state_dict().items()};epoch=ep+1
 model.load_state_dict(weights);model.eval();res={}
 for s,(x,mask,ids) in data.items():
  with torch.no_grad():new=model(torch.from_numpy((x-mu)/sd)).squeeze(-1).numpy()
  prior=logit(x.reshape(-1,FEATURES),old).reshape(mask.shape);res[s]={'old':retrieval(prior,mask),'new':retrieval(new,mask),'pieces':len(set(ids.tolist()))}
 m=dict(mu=mu.tolist(),sd=sd.tolist(),weights={k:v.tolist() for k,v in weights.items()},history=hist,best_epoch=epoch,exclude=old['exclude'],metrics=res,hard_per_group=HARD,seed=SEED);f=out/'model.json';f.write_text(json.dumps(m,indent=2)+'\n');(out/'model.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  model.json\n');print(res,flush=True)

def rerank(folder,mat,prev,new,out,scale,min_rows):
 start=time.monotonic();verify(mat,'matrix.sha256');verify(prev,'model.sha256');verify(new,'model.sha256');old=json.loads((prev/'model.json').read_text());m=json.loads((new/'model.json').read_text());z=np.load(mat/'matrix.npz');ids=list(z['ids']);S=z['S'];D=z['D'];rank=ranking(S[:,:,0]);imgs=dict(load_images(folder,scale));a=[];b=[]
 for id in ids:
  v=imgs[id];a.extend((extract(v,True),extract(v[::-1,::-1].copy(),True)));b.extend((extract(v,False),extract(v[::-1,::-1].copy(),False)))
 R,lens=pad(a);L,length=pad(b);pred={k:[] for k in ('baseline','old_blend','old_relative','new_model','new_blend','new_relative')};count=0
 for i in range(len(rank)):
  js=physical_order(rank[i],i)[:200]
  if not js:
   for k in pred:pred[k].append([])
   continue
  t=np.array([k for j in js for k in (j,j^1)],int);p=np.repeat(np.arange(len(js))+1,2);jj=np.repeat(t,5);pp=np.repeat(p,5);peak=np.tile(np.arange(5),len(t));valid=np.isfinite(S[i,jj,peak]);jj=jj[valid];pp=pp[valid];peak=peak[valid];lags=np.rint(D[i,jj,peak]*scale).astype(int);_,idx=np.unique(np.stack((jj,lags),1),axis=0,return_index=True);idx.sort();jj=jj[idx];pp=pp[idx];peak=peak[idx];lags=lags[idx];count+=len(jj);high=rank[i,js[0]];low=rank[i,js[-1]];base=np.clip((rank[i,jj]-low)/max(.001,high-low)-.10*(peak>0),0,1);a=np.empty(len(jj),'f');b=a.copy();ok=np.zeros(len(jj),bool)
  for k in range(0,len(jj),256):
   q=slice(k,k+256);f,ok[q]=feat(R[i,:,:lens[i]],L,jj[q],lags[q],length,min_rows);a[q]=logit(f,old);b[q]=logit(f,m)
  pred['baseline'].append([dict(j=int(j),lag=int(round(D[i,j,0]*scale)),score=float(rank[i,j])) for j in js[:12]])
  av=np.where(ok,sigmoid(a),0);bv=np.where(ok,sigmoid(b),0);scores=[('old_blend',.35*base+.65*av),('old_relative',.35*base+.65*relative_logit(a,ok)),('new_model',np.where(ok,b,-1e9)),('new_blend',.35*base+.65*bv),('new_relative',.35*base+.65*relative_logit(b,ok))]
  for mode,v in scores:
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
 else:rerank(*map(Path,v[:5]),float(v[5]),int(v[6]))
