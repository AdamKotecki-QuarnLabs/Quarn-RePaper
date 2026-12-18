"""Blind four-piece support on real scan masks; no reference positions loaded."""
from pathlib import Path
from functools import lru_cache
import sys
import numpy as np
from context_s09e import images
from rank_s09i import predict
from paper_s09d import ranking
from edges_s09a import read
from context_s09e import write
ROOT=Path(__file__).parent/'docs'
def top_ranks(score):
    order=np.argsort(-score,axis=1,kind='stable')
    rank=np.empty_like(order)
    np.put_along_axis(rank,order,np.broadcast_to(np.arange(1,len(score)+1),order.shape),axis=1)
    return rank

def short_neighbors(rows,n,perm=None):
    out=[[] for _ in range(n)]
    for r in rows:
        if r['side'] not in 'BT':continue
        i=2*(int(r['src'])-1)+int(r['side']=='T')
        j=2*(int(r['dst'])-1)+(i%2^int(r['turn']))
        if perm is not None:j=int(perm[j])
        if i//2!=j//2:out[i].append((j,int(r['side_rank'])))
    return out

class Geometry:
    def __init__(self,imgs):
        self.m=[im[:,:,3]>0 for im in imgs]
        self.h=np.array([len(m) for m in self.m])
        self.area=np.array([m.sum() for m in self.m])
        self.l=[np.where(m.any(1),m.argmax(1),97) for m in self.m]
        self.r=[np.where(m.any(1),96-m[:,::-1].argmax(1),-1) for m in self.m]
        self.t=[np.where(m.any(0),m.argmax(0),999) for m in self.m]
        self.b=[np.where(m.any(0),len(m)-1-m[::-1].argmax(0),-999) for m in self.m]
    @lru_cache(None)
    def long(self,i,j,t):
        lo=max(0,t);hi=min(self.h[i],self.h[j]+t)
        if hi<=lo:return 999
        l=self.l[j][lo-t:hi-t];r=self.r[i][lo:hi]
        return int(np.max(r-l)+1)
    @lru_cache(None)
    def short(self,i,j):
        return int(np.max(self.b[i]-self.t[j])+1)
    def overlapping(self,i,j,x,y):
        lo=max(0,y);hi=min(self.h[i],self.h[j]+y)
        if hi<=lo:return 0.
        l1,r1=self.l[i][lo:hi],self.r[i][lo:hi]
        l2,r2=self.l[j][lo-y:hi-y]+x,self.r[j][lo-y:hi-y]+x
        overlap=np.maximum(0,np.minimum(r1,r2)-np.maximum(l1,l2)+1).sum()
        return float(overlap/min(self.area[i],self.area[j]))
    def closure(self,i,j,k,l,t,u):
        # A=(0,0), B=(x,t), C=(0,y), D=(x,t+z).
        x=self.long(i,j,t);y=self.short(i,k);z=self.short(j,l)
        dx=x-self.long(k,l,u);dy=t+z-y-u
        return dx,dy,((0,0),(x,t),(0,y),(x,t+z))
    def collision(self,ids,xy):
        return max(self.overlapping(ids[a],ids[b],xy[b][0]-xy[a][0],xy[b][1]-xy[a][1])
                   for a in range(4) for b in range(a+1,4))

def support(score,t,short,geom):
    rr=top_ranks(score); rr=np.minimum(rr,top_ranks(score.T).T)
    eligible=(rr<=20)&np.isfinite(score)
    out=np.zeros_like(score);uncon=np.zeros_like(score);counts=dict(candidate=int(eligible.sum()),cycles=0,closed=0,collision=0,accepted=0)
    witnesses=[]
    for i,j in zip(*np.nonzero(eligible)):
        best=None
        for k,r in short[i]:
            for l,s in short[j]:
                if len({i//2,j//2,k//2,l//2})<4 or not eligible[k,l]:continue
                counts['cycles']+=1
                v=float((r*s*int(rr[k,l]))**(-1/3))
                uncon[i,j]=max(uncon[i,j],v)
                dx,dy,xy=geom.closure(int(i),int(j),k,l,int(t[i,j]),int(t[k,l]))
                if abs(dx)>8 or abs(dy)>29:continue
                counts['closed']+=1
                overlap=geom.collision((i,j,k,l),xy)
                if overlap>.01:counts['collision']+=1;continue
                counts['accepted']+=1
                val=v*np.exp(-.5*((dx/8)**2+(dy/29)**2))
                if val>out[i,j]:
                    out[i,j]=val;best=dict(i=int(i),j=int(j),k=k,l=l,dx=dx,dy=dy,overlap=round(overlap,6),support=round(float(val),8),x=xy[1][0],y=xy[1][1],cy=xy[2][1],dy_pos=xy[3][1])
        if best:witnesses.append(best)
    reverse=lambda m:m.T[np.arange(len(m))^1][:,np.arange(len(m))^1]
    return np.maximum(out,reverse(out)),np.maximum(uncon,reverse(uncon)),counts,witnesses
def run(folder,old,feat,work):
    im=images(folder);n=len(im);geom=Geometry(im)
    with np.load(old/'peaks.npz') as z:t=z['y'][:,:,0];s=z['s'][:,:,0]
    with np.load(feat/'features.npz') as z:base=ranking(s+.30*z['direction']+.42*z['contour'])
    predict(base,t,'baseline',work)
    assert (work/'baseline.csv').read_bytes()==(ROOT/'S09i/joint.csv').read_bytes()
    short=short_neighbors(read(ROOT/'S09e/auto.csv'),n)
    main,uncon,c,wit=support(base,t,short,geom)
    rng=np.random.default_rng(20261218);idx=np.arange(n//2)
    for group in np.array_split(np.argsort(geom.h[::2],kind='stable'),10):idx[group]=rng.permutation(group)
    perm=(2*idx[:,None]+np.arange(2)).ravel()
    null,_,nc,_=support(base,t,short_neighbors(read(ROOT/'S09e/auto.csv'),n,perm),geom)
    for label,v in [('geometry',main),('no_geometry',uncon),('permuted',null)]:
        predict(base+2*v,t,label,work)
    write(work/'counts.csv',[dict(mode='geometry',**c),dict(mode='permuted',**nc)])
    write(work/'witnesses.csv',wit)
    np.savez_compressed(work/'support.npz',main=main,uncon=uncon,null=null)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
