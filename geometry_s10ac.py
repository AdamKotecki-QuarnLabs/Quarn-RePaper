"""Measure geometry on original rectified images, without reference key."""
import csv, json, math, hashlib
from pathlib import Path
import numpy as np
from functools import lru_cache

def metric(imgs):
    return [len(a) for a in imgs],[float(np.median(len(a)-1-(a[::-1,19:78,3]>0).argmax(0))+.5) for a in imgs]

def restore(folder,geom,out):
    from context_s09e import images
    imgs=images(folder);h,d=metric(imgs)
    expected=json.loads(geom.read_text())
    assert h==expected['h'] and d==expected['d'], 'oriented piece identity mismatch'
    np.savez_compressed(out,**{f'piece{i:03}':a for i,a in enumerate(imgs[::2])})
    return imgs

def paper(im):
    return (im[:,:,3]>0)&((im[:,:,1]>=85)|(im[:,:,2]<135))

def overlap(a,b,dx,dy):
    """Intersection divided by smaller full paper area, not bbox."""
    x0=max(0,dx);x1=min(a.shape[1],dx+b.shape[1]);y0=max(0,dy);y1=min(a.shape[0],dy+b.shape[0])
    if x0>=x1 or y0>=y1:return 0.
    return float((a[y0:y1,x0:x1]&b[y0-dy:y1-dy,x0-dx:x1-dx]).sum()/max(1,min(a.sum(),b.sum())))

def long_offset(a,b,lag):
    y=np.arange(max(0,lag),min(len(a),len(b)+lag))
    if not len(y):return None
    aa=a[y];bb=b[y-lag];valid=(aa.sum(1)>46)&(bb.sum(1)>46)
    if valid.sum()<40:return None
    ra=a.shape[1]-1-aa[valid,::-1].argmax(1)
    lb=bb[valid].argmax(1)
    return int(np.rint(np.median(ra+1-lb)))

def short_shift(a,b):
    # S09e color objective on oriented downward-facing ends.
    p,phase,q,ink=a;v,ph,r,j=b;pitch=123.
    best=(-np.inf,0)
    for k in range(-6,7):
        a0,b0=slice(6,55),slice(6+k,55+k)
        u=p[a0]+v[::-1][b0]+1;mid=u.mean()
        loss=np.minimum(np.abs(u-mid),12.).mean()
        delta=abs((mid-phase-ph+pitch/2)%pitch-pitch/2)
        rule=min(1,min(q,r)/.45)*np.exp(-.5*(delta/8)**2)
        x,y=ink[a0],j[::-1][b0];gap=((x-y)**2).sum();mass=(x*x+y*y).sum()
        score=-loss/4.-.045*abs(k)+1.2*rule+1.15*(mass-1.6*gap)/(mass+3)
        if score>best[0]:best=(score,k)
    return -best[1]

def short_y(a,b,dx):
    # b is already rotated into its assembled orientation; align original mask tips.
    x=np.arange(24,73);xb=x-dx
    aa=a[:,x];bb=b[:,xb];valid=aa.any(0)&bb.any(0)
    if valid.sum()<30:return None
    last=len(a)-1-aa[::-1].argmax(0);first=bb.argmax(0)
    return int(np.rint(np.median((last+1-first)[valid])))

class Geometry:
    def __init__(self,imgs):
        from color_s09e import profile
        self.imgs=imgs;self.m=[paper(a) for a in imgs];self.p=[profile(a) for a in imgs]
    @lru_cache(None)
    def long(self,a,b,l):
        return long_offset(self.m[a],self.m[b],l)
    @lru_cache(None)
    def short(self,a,C):
        dx=short_shift(self.p[a],self.p[C^1]);dy=short_y(self.m[a],self.m[C],dx)
        return dx,dy
    def cycle(self,a,b,L,C,D,T):
        ab=self.long(a,b,L);cd=self.long(C,D,T);cx,cy=self.short(a,C);sx,sy=self.short(b,D)
        if ab is None or cd is None or cy is None or sy is None:return None
        # D has two independently measured routes. Preserve positions from upper then vertical route;
        # also evaluate the alternative lower route, use worst collision across both.
        d1=(ab+sx,L+sy);d2=(cx+cd,cy+T)
        p=[(0,0),(ab,L),(cx,cy),d1];ids=[a,b,C,D]
        def collision(pos):
            return max(overlap(self.m[ids[i]],self.m[ids[j]],pos[j][0]-pos[i][0],pos[j][1]-pos[i][1]) for i in range(4) for j in range(i+1,4))
        return dict(dx=abs(d1[0]-d2[0]),dy=abs(d1[1]-d2[1]),collision=max(collision(p),collision(p[:3]+[d2])),pos=p,alternative=d2)
