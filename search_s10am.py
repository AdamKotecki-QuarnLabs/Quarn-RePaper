"""Broaden physical lateral hypotheses without access to any reference key."""
import argparse,csv,hashlib,json,time
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from paper_s09d import ranking
from PIL import Image
from rank_s10al import profiles
SEPARATION=15 # half-resolution pixels; 30 original pixels

def peaks(z,lags,k=3,separation=SEPARATION):
 z=z.copy();scores=[];pos=[];rows=np.arange(len(z))
 for _ in range(k):
  ix=z.argmax(1);v=z[rows,ix];scores.append(v.copy());pos.append(lags[ix]);
  for d in range(-separation,separation+1):
   j=ix+d;ok=(j>=0)&(j<z.shape[1]);z[rows[ok],j[ok]]=-np.inf
 return np.stack(scores,axis=1),np.stack(pos,axis=1)

def prepare(folder):
 rows=list(csv.DictReader((folder/'pieces.csv').open()));ids=[];imgs=[];cv2.setNumThreads(2)
 for r in rows:
  if int(r['review']):continue
  f=folder/'pieces'/f"{r['id']}.png";assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];im=np.array(Image.open(f));h,w=im.shape[:2];im=cv2.resize(im,(max(1,round(w/2)),max(1,round(h/2))),interpolation=cv2.INTER_AREA);im[:,:,3]=np.where(im[:,:,3]>=128,255,0);ids.append(r['id']);imgs.extend((im,im[::-1,::-1].copy()))
 return ids,imgs

def generate(folder,out):
 start=time.monotonic();ids,imgs=prepare(folder);n=len(imgs);lags=np.arange(-450,451);lp,rp=[[profiles(v,side) for v in imgs] for side in (False,True)];L,R=[fft.rfft(np.stack([v[0] for v in p]),n=1024) for p in (lp,rp)];S=np.full((n,n,5),-np.inf,'f');D=np.zeros((n,n,5),'i2')
 for i in range(n):
  def conv(a,b):return fft.irfft(a*b.conj(),n=1024)[:,:,lags]
  xy=conv(R[i,:4],L[:,:4]);aa=conv(R[i,4:8],L[:,8:9]);bb=conv(R[i,8:9],L[:,4:8]);ln=conv(R[i,8:9],L[:,8:9])[:,0];norm=(aa+bb).clip(0);sim=(2*xy/(norm+np.array([3.,3.,1.,18.])[None,:,None])).transpose(1,0,2);compat=sim[:2]-.27*((norm[:,:2]-2*xy[:,:2])/(norm[:,:2]+4)).transpose(1,0,2);total=compat[0]+.28*compat[1]+.34*sim[2]+.16*sim[3];valid=(ln>=77)&(np.arange(n)[:,None]//2!=i//2);z=np.where(valid,total,-np.inf);S[i,:,:3],D[i,:,:3]=peaks(z,lags)
  for p,f in ((3,2),(4,3)):
   q=np.where(valid,sim[f],-np.inf);S[i,:,p]=q.max(1);D[i,:,p]=lags[q.argmax(1)]
  if i%100==0:print('rank',i,round(time.monotonic()-start,1),flush=True)
 out.mkdir(exist_ok=True,parents=True);np.savez_compressed(out/'matrix.npz',ids=np.array(ids),S=S,D=D*2);(out/'matrix.sha256').write_text(hashlib.sha256((out/'matrix.npz').read_bytes()).hexdigest()+'  matrix.npz\n');print('elapsed',time.monotonic()-start,flush=True)

def physical_order(row,i):
 used={i//2};out=[]
 for j in np.argsort(-row,kind='stable'):
  if not np.isfinite(row[j]):break
  if j//2 not in used:out.append(int(j));used.add(j//2)
 return out

def pool(orders,i,k=50):
 """30 base + 10 line + 10 contour, skipping duplicate physical IDs."""
 b,l,c=orders;sel=b[:30];used={j//2 for j in sel}|{i//2}
 for source in (l,c):
  count=0
  for j in source:
   if j//2 in used:continue
   sel.append(j);used.add(j//2);count+=1
   if count==10 or len(sel)>=k:break
 for j in b:
  if len(sel)>=k:break
  if j//2 not in used:sel.append(j);used.add(j//2)
 return sel[:k]

def selections(out):
 from evaluate_s10al import verify
 verify(out,'matrix.sha256');z=np.load(out/'matrix.npz');ids=z['ids'];S=z['S'];D=z['D'];ranks=[ranking(S[:,:,j]) for j in (0,3,4)];n=len(ranks[0]);pred={}
 for i in range(n):
  orders=[physical_order(a[i],i) for a in ranks];b=orders[0][:50];u=pool(orders,i);line=orders[1][:50];shape=orders[2][:50];pred[f'{ids[i//2]}:{i%2}']={k:[dict(dst=str(ids[j//2]),turn=j%2,lag=int(D[i,j,0]),score=float(ranks[0][i,j]),variants=[dict(turn=t%2,lags=[int(D[i,t,p]) if np.isfinite(S[i,t,p]) else None for p in range(5)]) for t in (j,j^1)]) for j in v] for k,v in [('base',b),('mixed',u),('line',line),('shape',shape)]}
 (out/'predictions.json').write_text(json.dumps(pred,separators=(',',':'))+'\n');(out/'predictions.sha256').write_text(hashlib.sha256((out/'predictions.json').read_bytes()).hexdigest()+'  predictions.json\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();generate(a.folder,a.out);selections(a.out)
