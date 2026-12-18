"""Frozen P3 transfer, scale from unlabelled component geometry only."""
import argparse,csv,hashlib,json,time
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter1d as smooth
from PIL import Image
from search_s10am import selections

# P2 effective median height 328; P3 median height 230; ratio .7012.
MIN_ROWS=54; SEP=11; MARGIN=6; TOLERANCE=10.0

def profiles(im,right):
 m=im[:,:,3]>=128;g=im[:,:,1].astype(float);r=im[:,:,0].astype(float)
 valid=(m.sum(1)>25)&(np.arange(len(m))>=MARGIN)&(np.arange(len(m))<len(m)-MARGIN)
 edge=m.shape[1]-1-m[:,::-1].argmax(1) if right else m.argmax(1);x=edge[:,None]+(-1 if right else 1)*np.arange(1,7)[None,:];x=x.clip(0,m.shape[1]-1);y=np.arange(len(m))[:,None];ink=np.clip((165-g[y,x])/125,0,1)*m[y,x]
 line=np.clip((220-r)/100,0,1)*(g>118)*m;line=smooth(line.sum(1)/np.maximum(1,m.sum(1)),1)
 contour=np.interp(np.arange(len(m)),np.where(valid)[0],edge[valid]) if valid.any() else np.zeros(len(m));contour=smooth(contour,.7)-smooth(contour,6)
 s=np.stack([smooth(ink[:,:3].mean(1),.9),smooth(ink[:,3:].mean(1),1.1),line,contour])*valid
 return np.vstack([s,s*s,valid]).astype('f')

def peaks(z,lags):
 z=z.copy();scores=[];pos=[];rows=np.arange(len(z));grid=np.arange(z.shape[1])[None,:]
 for _ in range(3):
  ix=z.argmax(1);scores.append(z[rows,ix].copy());pos.append(lags[ix]);z[np.abs(grid-ix[:,None])<=SEP]=-np.inf
 return np.stack(scores,1),np.stack(pos,1)

def generate(folder,out):
 start=time.monotonic();cv2.setNumThreads(2);ids=[];imgs=[]
 for r in csv.DictReader((folder/'pieces.csv').open()):
  if int(r['review']):continue
  f=folder/'pieces'/f"{r['id']}.png";assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'];a=np.asarray(Image.open(f));ids.append(r['id']);imgs.extend((a,a[::-1,::-1].copy()))
 n=len(imgs);length=np.array([len(v) for v in imgs]);L=[profiles(v,False) for v in imgs];R=[profiles(v,True) for v in imgs];short=np.where(length<=256)[0];long=np.where(length>256)[0];groups=[g for g in (short,long) if len(g)];spectra={}
 def spec(side,inds,nfft):
  a=np.zeros((len(inds),9,nfft),'f')
  for k,i in enumerate(inds):a[k,:,:length[i]]=side[i]
  return fft.rfft(a,axis=-1)
 S=np.full((n,n,5),-np.inf,'f');D=np.zeros((n,n,5),'i2')
 for i in range(n):
  for gidx,inds in enumerate(groups):
   # Use a fixed FFT length per group pair; no circular alias on valid lags.
   h=256 if length[i]<=256 else int(length.max());w=int(length[inds].max());nfft=fft.next_fast_len(h+w-1);key=(gidx,nfft)
   if key not in spectra:spectra[key]=spec(L,inds,nfft)
   l=spectra[key];r=fft.rfft(R[i],n=nfft);lags=np.arange(-w+MIN_ROWS,h-MIN_ROWS+1)
   if not len(lags):continue
   def conv(a,b):return fft.irfft(a*b.conj(),n=nfft)[:,:,lags]
   xy=conv(r[:4],l[:,:4]);aa=conv(r[4:8],l[:,8:9]);bb=conv(r[8:9],l[:,4:8]);ln=conv(r[8:9],l[:,8:9])[:,0];norm=(aa+bb).clip(0);sim=(2*xy/(norm+np.array([3.,3.,1.,18.])[None,:,None])).transpose(1,0,2);compat=sim[:2]-.27*((norm[:,:2]-2*xy[:,:2])/(norm[:,:2]+4)).transpose(1,0,2);total=compat[0]+.28*compat[1]+.34*sim[2]+.16*sim[3];valid=(ln>=MIN_ROWS)&(inds[:,None]//2!=i//2);z=np.where(valid,total,-np.inf);S[i,inds,:3],D[i,inds,:3]=peaks(z,lags)
   for p,f in ((3,2),(4,3)):
    q=np.where(valid,sim[f],-np.inf);S[i,inds,p]=q.max(1);D[i,inds,p]=lags[q.argmax(1)]
  if i%100==0:print('rank',i,round(time.monotonic()-start,1),flush=True)
 out.mkdir(exist_ok=True,parents=True);np.savez_compressed(out/'matrix.npz',ids=np.array(ids),S=S,D=D);(out/'matrix.sha256').write_text(hashlib.sha256((out/'matrix.npz').read_bytes()).hexdigest()+'  matrix.npz\n');print('elapsed',time.monotonic()-start,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();generate(a.folder,a.out);selections(a.out)
