"""Anonymous auxiliary prediction. Never imports reference labels or dataset paths."""
import argparse,json
from pathlib import Path
import cv2,numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
SEED=2026121911

def mask_contour(im,contour):
    m=np.zeros(im.shape[:2],np.uint8)
    cv2.fillPoly(m,[contour[:,::-1].astype(np.int32)],1)
    return m.astype(bool)
def hist(v,bins,ran):
    h=np.histogram(v,bins=bins,range=ran)[0].astype(float)
    return h/max(1,h.sum())
def features(im,mask):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB)
    a=np.concatenate([hist(lab[...,c][mask],16,(0,256)) for c in range(3)])/3
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    gx=cv2.Sobel(gray,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(gray,cv2.CV_32F,0,1,ksize=3)
    mag=np.hypot(gx,gy);angle=np.arctan2(gy,gx)%np.pi
    w=np.histogram(angle[mask],bins=8,range=(0,np.pi),weights=mag[mask])[0].astype(float)
    w/=max(1e-8,w.sum())
    t=np.concatenate([w,hist(np.clip(mag[mask],0,4),16,(0,4))])/2
    return a,t
def arc_windows(contour,centers=32,length=96,samples=13):
    p=np.asarray(contour[:,::-1],float)
    p=np.vstack([p,p[0]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    keep=np.r_[True,np.diff(s)>0];s=s[keep];p=p[keep]
    if s[-1]<=0:raise ValueError('zero contour')
    t=(np.linspace(0,s[-1],centers,endpoint=False)[:,None]+np.linspace(-length/2,length/2,samples))%s[-1]
    return np.stack([np.interp(t,s,p[:,j]) for j in (0,1)],axis=-1)
def chord(w):
    d=w[:,-1]-w[:,0];theta=np.arctan2(d[:,1],d[:,0])
    x=w-w[:,0,None,:]
    u=x[...,0]*np.cos(theta[:,None])+x[...,1]*np.sin(theta[:,None])
    v=-x[...,0]*np.sin(theta[:,None])+x[...,1]*np.cos(theta[:,None])
    return np.stack([u,v],axis=-1).reshape(len(w),-1)/96
def shape_matrix(windows):
    a=np.stack([chord(w) for w in windows]); b=np.stack([chord(w[:,::-1]) for w in windows])
    n,k,d=a.shape;flat=b.reshape(n*k,d);cost=np.zeros((n,n))
    for i in range(n):
        cost[i]=cdist(a[i],flat,'sqeuclidean').reshape(k,n,k).min(axis=(0,2))
    return (cost+cost.T)/2
def fuse(a,b):
    # Rank aggregation is invariant to relative distance scales.
    n=len(a)
    out=[]
    for m in (a,b):
        x=m.copy();np.fill_diagonal(x,np.inf)
        out.append(rankdata(x,axis=1,method='average')/(n-1))
    return sum(out)
def pairing(path):
    z=np.load(path,allow_pickle=False);n=len(z.files)//2;w=[];f=[]
    for i in range(n):
        im=z[f'i{i:03}'];c=z[f'c{i:03}']
        w.append(arc_windows(c))
        f.append(features(im,mask_contour(im,c))[0])
    shape=shape_matrix(w);color=cdist(f,f,'cityblock')
    return dict(shape=shape,appearance=color,rank_sum=fuse(shape,color))
def dunhuang(path):
    z=np.load(path,allow_pickle=False);a=[];t=[]
    for i in range(len(z.files)):
        im=z[f'i{i:03}'];m=im[...,3]>127
        if not m.any():raise ValueError('empty alpha')
        f,g=features(im[...,:3][:,:,::-1].copy(),m);a.append(f);t.append(g)
    A=cdist(a,a,'cityblock');T=cdist(t,t,'cityblock')
    return dict(appearance=A,texture=T,rank_sum=fuse(A,T))
def edge_costs(images):
    # same single-face L1 as S07; normalized across right and down.
    H=cdist(images[:,:,-1],images[:,:,0],'cityblock')/images.shape[1]/255
    V=cdist(images[:,-1,:],images[:,0,:],'cityblock')/images.shape[2]/255
    np.fill_diagonal(H,np.inf);np.fill_diagonal(V,np.inf);return H,V
def objective(g,H,V):return float(H[g[:,:-1],g[:,1:]].sum()+V[g[:-1],g[1:]].sum())
def greedy(H,V,rng,shape=(11,19)):
    h,w=shape;n=h*w;g=np.full(shape,-1,int)
    g[rng.integers(h),rng.integers(w)]=rng.integers(n)
    unused=np.ones(n,bool);unused[g[g>=0]]=False
    for _ in range(n-1):
        cand=[]
        for y,x in zip(*np.where(g<0)):
            terms=[]
            if x>0 and g[y,x-1]>=0:terms.append(H[g[y,x-1]])
            if x<w-1 and g[y,x+1]>=0:terms.append(H[:,g[y,x+1]])
            if y>0 and g[y-1,x]>=0:terms.append(V[g[y-1,x]])
            if y<h-1 and g[y+1,x]>=0:terms.append(V[:,g[y+1,x]])
            if terms:cand.append((len(terms),y,x,terms))
        count=max(c[0] for c in cand);best=None
        for c,y,x,terms in cand:
            if c!=count:continue
            val=np.mean(terms,axis=0);val[~unused]=np.inf
            # fixed random tie-break, not key-dependent.
            v=val.min();ids=np.flatnonzero(val==v);j=int(rng.choice(ids))
            rec=(v,float(rng.random()),y,x,j)
            if best is None or rec<best:best=rec
        _,_,y,x,j=best;g[y,x]=j;unused[j]=False
    return g
def refine(g,H,V,rng,steps=6000):
    g=g.copy();h,w=g.shape;n=h*w;a=g.ravel()
    edges=[[] for _ in range(n)]
    for y in range(h):
        for x in range(w):
            i=y*w+x
            for j,axis in [(i+1,0)]*(x<w-1)+[(i+w,1)]*(y<h-1):
                e=(i,j,axis);edges[i].append(e);edges[j].append(e)
    mat=[H,V]
    for _ in range(steps):
        i,j=map(int,rng.integers(n,size=2))
        if i==j:continue
        ee=set(edges[i]+edges[j])
        before=sum(mat[k][a[u],a[v]] for u,v,k in ee)
        a[i],a[j]=a[j],a[i]
        after=sum(mat[k][a[u],a[v]] for u,v,k in ee)
        if after>=before:a[i],a[j]=a[j],a[i]
    return g
def cumcm(path):
    images=np.load(path,allow_pickle=False)['images'];H,V=edge_costs(images)
    rng=np.random.default_rng(SEED);initial=[greedy(H,V,rng) for _ in range(12)]
    initial.sort(key=lambda g:objective(g,H,V))
    best=initial[:3];new=[refine(g,H,V,rng) for g in best]
    new.sort(key=lambda g:objective(g,H,V))
    return dict(right=H,down=V,initial=np.stack(best),refined=np.stack(new))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['pairing','dunhuang','cumcm']);p.add_argument('input',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    np.savez_compressed(a.out,**globals()[a.kind](a.input))
