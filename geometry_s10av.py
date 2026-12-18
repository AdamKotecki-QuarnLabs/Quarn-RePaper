"""Fixed-budget orientation alternatives and local seam evidence.
No partner labels. Reuses frozen S10as/S10at scores, 200 IDs x <=3 placements.
"""
import argparse,hashlib,time
from pathlib import Path
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
from router_s10au import load_lanes,allocate
from search_s10am import physical_order
from learn_s10ap import load_images
from generator_s10as import SETTINGS

POLICIES=('single','two_orient','score3')
SHARES=(0.,.5,1.)
MODES=tuple(f'{s}_{p}' for s in SHARES for p in POLICIES)
N=200

def hypotheses(S,D,j,policy):
    a=j;b=j^1
    allp=[(v,k,float(S[v,k]),int(round(D[v,k]))) for v in (a,b) for k in range(3) if np.isfinite(S[v,k])]
    if policy=='single':ordered=[p for p in allp if p[0]==a]
    elif policy=='score3':ordered=sorted(allp,key=lambda p:-p[2])
    elif policy=='two_orient':
        first=[p for p in allp if p[1]==0]
        ordered=first+sorted([p for p in allp if p[1]!=0],key=lambda p:-p[2])
    else:raise ValueError(policy)
    used=set();out=[]
    for v,k,s,d in ordered:
        if (v,d) in used:continue
        used.add((v,d));out.append((v,k,s,d))
        if len(out)==3:break
    return out

def profile(a,right):
    m=a[:,:,3]>=128;h,w=m.shape;edge=w-1-m[:,::-1].argmax(1) if right else m.argmax(1)
    valid=m.sum(1)>25;y=np.arange(h)[:,None];d=np.arange(2,10)[None,:]
    x=(edge[:,None]+(-1 if right else 1)*d).clip(0,w-1)
    ok=m[y,x]&(abs(x-edge[:,None])==d)
    g=a[y,x,:3].astype('f').mean(2);ink=np.clip((185-g)/140,0,1)*ok
    near=ink[:,:3].sum(1)/np.maximum(1,ok[:,:3].sum(1));far=ink[:,3:].sum(1)/np.maximum(1,ok[:,3:].sum(1))
    ex=smooth(np.clip(1.6*near-.6*far,0,1),.8)
    return np.stack((valid,edge,ex,np.gradient(ex))).astype('f')

def local(a,b,lag,min_rows):
    """Lag in working-resolution pixels. Compare raw shape after removing lateral offset."""
    lo=max(0,lag);hi=min(a.shape[1],b.shape[1]+lag)
    if hi<=lo:return (0.,0.,0.)
    x=a[:,lo:hi];y=b[:,lo-lag:hi-lag];ok=(x[0]>0)&(y[0]>0)
    if ok.sum()<min_rows:return (0.,0.,0.)
    x=x[:,ok];y=y[:,ok];d=x[1]-y[1]
    # Account for sampling resolution, retain low-frequency geometry.
    contour=float(np.exp(-np.mean(abs(d-np.median(d)))/3))
    u,v=x[2],y[2];den=float(u@u+v@v);ink=float(2*(u@v)/max(den,1e-6));conf=min(1.,den/5)
    ink=.5+conf*(ink-.5)
    u,v=x[3],y[3];den=float(u@u+v@v);grad=.5+.5*float(2*(u@v)/max(den,1e-6));grad=.5+min(1.,den/.5)*(grad-.5)
    return contour,ink,grad

def run(folder,prior,votes,out,ds):
    start=time.monotonic();cv2.setNumThreads(1)
    ids,roots,S,D,scale,tol=load_lanes(prior,votes);_,min_rows,_,_,_=SETTINGS[ds]
    L=[];R={}
    for i,(ident,a) in enumerate(load_images(folder,scale)):
        assert ids[i]==ident
        for turn,im in enumerate((a,a[::-1,::-1].copy())):
            L.append(profile(im,False))
            if 2*i+turn in roots:R[2*i+turn]=profile(im,True)
    # P = orientation, peak index, generator score, native lag; F independent raw seam.
    P=np.full((len(MODES),len(roots),N,3,4),np.nan,'f');F=np.full((len(MODES),len(roots),N,3,3),np.nan,'f')
    for q,i in enumerate(roots):
        cache={};co,vo=[physical_order(S[q,l,:,0],i) for l in (0,1)]
        for mi,(share,policy) in enumerate((s,p) for s in SHARES for p in POLICIES):
            order=allocate(co,vo,share,N)
            for k,(j,l) in enumerate(order):
                for h,(v,pk,s,d) in enumerate(hypotheses(S[q,l],D[q,l]*scale,j,policy)):
                    P[mi,q,k,h]=(v,pk,s,d)
                    if (v,d) not in cache:cache[v,d]=local(R[int(i)],L[v],d,min_rows)
                    F[mi,q,k,h]=cache[v,d]
        if q%10==0:print(ds,q,len(roots),round(time.monotonic()-start,1),flush=True)
    out.mkdir(parents=True,exist_ok=True)
    p=out/'placements.npz';np.savez_compressed(p,ids=ids,roots=roots,modes=MODES,P=P,F=F,scale=scale,tol=tol)
    (out/'placements.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  placements.npz\n')
    print(ds,'done',int(np.isfinite(P[...,0]).sum()),round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ds',choices=SETTINGS)
    for k in ('folder','prior','votes','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.prior,a.votes,a.out,a.ds)
