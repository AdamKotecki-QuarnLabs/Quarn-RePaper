"""Blind pairwise vertical alignment. Inputs: anonymized arrays and pre-trained D2 weights."""
import sys,hashlib
from pathlib import Path
import cv2 as cv
import torch
from torch import nn
import numpy as np
from scipy.ndimage import gaussian_filter1d
cv.setNumThreads(1)
torch.set_num_threads(3)
torch.use_deterministic_algorithms(True)
PAD=128
CENTERS=(0,-59,59,-118,118)
def align(a,b,y=None):
    if y is None:
        start,end=210,min(len(a),len(b))-210
    else:
        start,end=max(100,y-147),min(len(a),len(b)-100,y+148)
    l=a[start:end];r=b[start-100:end+100]
    corr=cv.matchTemplate(r[:,None],l[:,None],cv.TM_CCORR_NORMED).ravel()
    k=int(corr.argmax())
    return k-100,float(corr[k])

def collect(folder):
    left=[];right=[];counts=[];delta=[];evidence=[]
    for path in sorted(folder.glob('*.npz')):
        with np.load(path) as a:
            assert set(a.files)=={'profiles','valid','raw','height','left','centers','pool'}
            p,v,w,h=(a[k] for k in ('profiles','valid','raw','height'))
            for i,y,candidates in zip(a['left'],a['centers'],a['pool'],strict=True):
                assert set(candidates)==set(range(len(w)))-{i}
                counts.append(len(candidates))
                def crop(g,side):
                    j=np.arange(y-250,y+251)+PAD
                    q=p[g,side][:,j.clip(0,p.shape[-1]-1)].copy()
                    q[:,~v[g,j.clip(0,p.shape[-1]-1)]|(j<0)|(j>=p.shape[-1])]=np.nan
                    return q
                left.append(crop(i,1))
                for j in candidates:
                    full=align(w[i,1,:h[i]],w[j,0,:h[j]])
                    local=align(w[i,1,:h[i]],w[j,0,:h[j]],y)
                    right.append(crop(j,0))
                    delta.append((int(round((int(h[j])-int(h[i]))/2)),full[0],local[0]))
                    evidence.append((full[1],local[1]))
    return np.stack(left),np.stack(right),np.array(counts),np.array(delta),np.array(evidence)

def networks(path):
    models=[]
    with np.load(path) as weights:
        for seed in (1712,1713,1714):
            m=nn.Sequential(nn.Conv1d(17,24,5,padding=2),nn.SiLU(),
                        nn.Conv1d(24,16,5,padding=2),nn.SiLU(),
                        nn.Conv1d(16,12,3,padding=1),nn.SiLU(),
                        nn.AdaptiveAvgPool1d(1),nn.Flatten(),nn.Linear(12,1))
            m.load_state_dict({k:torch.from_numpy(weights[f'{seed}_both_{k}']) for k in m.state_dict()})
            models.append(m.eval())
    return models

def window(x,offset):
    indices=np.broadcast_to(np.arange(221,280)+np.asarray(offset).reshape(-1,1),(len(x),59))
    w=np.take_along_axis(x,indices[:,None,:],axis=2)
    q=gaussian_filter1d(w[:,0],1,axis=-1)
    w[:,0]=q-q.mean(1,keepdims=True)
    return w.astype('f')

def features(a,b):
    # Equivalent to model_s09b.features, copied to keep the scoring script self-contained.
    x=a[:,0,4:55].copy();x-=x.mean(1,keepdims=True)
    best=np.full(len(x),1e8);match=np.zeros_like(x)
    for k in range(-4,5):
        z=b[:,0,4+k:55+k];z=z-z.mean(1,keepdims=True)
        s=np.sqrt(np.mean((x-z)**2,axis=1))+.1*abs(k)
        take=s<best;match[take]=z[take];best[take]=s[take]
    diff=x-match
    shape=np.stack((x/6,match/6,diff/3,abs(diff)/3,abs(np.diff(diff,axis=1,prepend=diff[:,:1]))),1)
    l=a[:,1:,4:-4];r=b[:,1:,4:-4]
    return torch.from_numpy(np.concatenate([shape,l,r,abs(l-r),l*r],axis=1))

@torch.no_grad()
def run(folder,weights,out):
    models=networks(weights)
    a,b,n,dy,cc=collect(folder)
    assert a.shape[0]==1045 and len(b)==23171
    S=np.full((5,5,len(b)),np.nan,'f')
    for j,c in enumerate(CENTERS):
        l=np.repeat(window(a,c),n,axis=0)
        for k,d in enumerate([dy[:,0],dy[:,1],dy[:,2],dy[:,1]-3,dy[:,1]+3]):
            r=window(b,c+d)
            ok=np.isfinite(l).all((1,2))&np.isfinite(r).all((1,2))
            x=features(l[ok],r[ok])
            score=torch.stack([torch.cat([m(t).flatten() for t in x.split(768)]) for m in models]).mean(0)
            S[k,j,ok]=score.numpy()
        print('window',c,flush=True)
    np.savez_compressed(out,scores=S,counts=n,dy=dy,cc=cc)
    print(hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
