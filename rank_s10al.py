"""P2 lateral proposal generator, independent of reference data. Extends S09d scale only."""
import argparse,csv,hashlib,json
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter1d as smooth
from paper_s09d import ranking
from PIL import Image
from perturb_s10aj import score

def profiles(im,right):
 m=im[:,:,3]>0;g=im[:,:,1].astype(float);r=im[:,:,0].astype(float);b=im[:,:,2].astype(float)
 valid=(m.sum(1)>25)&(np.arange(len(m))>=9)&(np.arange(len(m))<len(m)-9);edge=m.shape[1]-1-m[:,::-1].argmax(1) if right else m.argmax(1);x=edge[:,None]+(-1 if right else 1)*np.arange(1,7)[None,:];x=x.clip(0,m.shape[1]-1);y=np.arange(len(m))[:,None];ink=np.clip((165-g[y,x])/125,0,1)*m[y,x]
 line=np.clip((220-r)/100,0,1)*(g>118)*m;line=line.sum(1)/np.maximum(1,m.sum(1));line=smooth(line,1)
 contour=np.interp(np.arange(len(m)),np.where(valid)[0],edge[valid]) if valid.any() else np.zeros(len(m));contour=smooth(contour,.7)-smooth(contour,6)
 s=np.stack([smooth(ink[:,:3].mean(1),.9),smooth(ink[:,3:].mean(1),1.1),line,contour])*valid
 packed=np.pad(np.vstack([s,s*s,valid]),((0,0),(0,512-len(m)))).astype('f')
 return packed,(valid,edge.astype(float)*2,line,smooth(ink.mean(1),.65))

def generate(folder,out):
 rows=list(csv.DictReader((folder/'pieces.csv').open()));ids=[];imgs=[];cv2.setNumThreads(2)
 for r in rows:
  if int(r['review']):continue
  im=np.array(Image.open(folder/'pieces'/f"{r['id']}.png"));assert hashlib.sha256((folder/'pieces'/f"{r['id']}.png").read_bytes()).hexdigest()==r['sha256'];h,w=im.shape[:2];im=cv2.resize(im,(max(1,round(w/2)),max(1,round(h/2))),interpolation=cv2.INTER_AREA);im[:,:,3]=np.where(im[:,:,3]>=128,255,0);ids.append(r['id']);imgs.extend((im,im[::-1,::-1].copy()))
 lp,rp=[[profiles(v,side) for v in imgs] for side in (False,True)];L,R=[fft.rfft(np.stack([v[0] for v in p]),n=1024) for p in (lp,rp)];n=len(imgs);lags=np.arange(-450,451);S=np.full((n,n),-np.inf,'f');D=np.zeros((n,n),'i2')
 for i in range(n):
  def conv(a,b):return fft.irfft(a*b.conj(),n=1024)[:,:,lags]
  xy=conv(R[i,:4],L[:,:4]);aa=conv(R[i,4:8],L[:,8:9]);bb=conv(R[i,8:9],L[:,4:8]);ln=conv(R[i,8:9],L[:,8:9])[:,0];norm=(aa+bb).clip(0);sim=(2*xy/(norm+np.array([3.,3.,1.,18.])[None,:,None])).transpose(1,0,2);compat=sim[:2]-.27*((norm[:,:2]-2*xy[:,:2])/(norm[:,:2]+4)).transpose(1,0,2);total=compat[0]+.28*compat[1]+.34*sim[2]+.16*sim[3];valid=(ln>=77)&(np.arange(n)[:,None]//2!=i//2);z=np.where(valid,total,-np.inf);S[i]=z.max(1);D[i]=lags[z.argmax(1)]
  if i%100==0:print('rank',i,flush=True)
 rank=ranking(S);out.mkdir(exist_ok=True,parents=True);pred={}
 for i,row in enumerate(rank):
  seen={i//2};res=[]
  for j in np.argsort(-row,kind='stable'):
   if not np.isfinite(row[j]):break
   if j//2 in seen:continue
   seen.add(j//2);lag=int(D[i,j]);e=score(rp[i][1],lp[j][1],lag,min_rows=50);res.append(dict(dst=ids[j//2],turn=int(j%2),lag=lag*2,rank=len(res)+1,score=float(row[j]),contour=e['contour'] if e else None))
   if len(res)==12:break
  pred[f'{ids[i//2]}:{i%2}']=res
 (out/'predictions.json').write_text(json.dumps(pred,indent=2)+'\n');(out/'predictions.sha256').write_text(hashlib.sha256((out/'predictions.json').read_bytes()).hexdigest()+'  predictions.json\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();generate(a.folder,a.out)
