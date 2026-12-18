"""Competing four-piece layouts, using independently proposed perpendicular seams.
No destination key; fixed input pool from S10av. Each AB hypothesis gets 4x4
below-neighbor combinations, with a pre-existing independent horizontal CD matrix.
"""
import argparse,hashlib,time,json
from functools import lru_cache
from pathlib import Path
import cv2,numpy as np
from geometry_s10av import profile,local
from geometry_s10ac import overlap
from evaluate_s10al import verify
from learn_s10ap import load_images

WIDTH=12;VERT=4;NSHORT=16
MODES=('0.0_two_orient','1.0_two_orient')

def desc(p):
    ix=np.flatnonzero(p[0]>0)
    if len(ix)<8:return np.zeros(96,'f'),0
    z=np.linspace(ix[0],ix[-1],32)
    edge=np.interp(z,np.arange(p.shape[1]),p[1]);edge-=np.median(edge)
    ink=np.interp(z,np.arange(p.shape[1]),p[2])
    grad=np.interp(z,np.arange(p.shape[1]),p[3])
    return np.concatenate((edge/6,ink*2,grad*3)).astype('f'),len(ix)

def offset(a,b,lag,min_rows):
    lo=max(0,lag);hi=min(a.shape[1],b.shape[1]+lag)
    if hi<=lo:return None
    x=a[:,lo:hi];y=b[:,lo-lag:hi-lag];ok=(x[0]>0)&(y[0]>0)
    if ok.sum()<min_rows:return None
    return int(np.rint(np.median(x[1,ok]+1-y[1,ok])))

def seam_score(a,b,l,min_rows):
    x=local(a,b,l,min_rows);return .50*x[0]+.35*x[1]+.15*x[2]

def vertical_options(a,Vbottom,Vtop,features,lengths):
    v,n=desc(Vbottom[a])
    if n<8:return []
    dist=np.mean((features-v)**2,axis=1)+.30*np.abs(np.log(np.maximum(lengths,1)/n))
    dist[(lengths<8)|(np.arange(len(lengths))//2==a//2)]=np.inf
    shortlist=np.argsort(dist,kind='stable')[:NSHORT*2];best=[];seen=set()
    for b in shortlist:
        if not np.isfinite(dist[b]):continue
        b=int(b);p=Vbottom[a];q=Vtop[b];m=max(8,int(.60*min(n,lengths[b])))
        center=int(round((p.shape[1]-q.shape[1])/2))
        radius=max(2,int(min(n,lengths[b])*.18))
        cand=[]
        for l in range(center-radius,center+radius+1):
            dy=offset(p,q,l,m)
            if dy is not None:cand.append((seam_score(p,q,l,m),l,dy))
        if not cand:continue
        s,dx,dy=max(cand,key=lambda g:g[0])
        best.append((b,dx,dy,s))
    best.sort(key=lambda t:(-t[3],t[0],t[1]))
    out=[]
    for b,dx,dy,s in best:
        if b//2 in seen:continue
        seen.add(b//2);out.append((b,dx,dy,s))
        if len(out)==VERT:break
    return out

def geometry(a,b,c,d,ab,ac,bd,cd):
    # A at origin, B to right, C below A, D below B. Two independent routes to D.
    ax,ay=ab;cx,cy=ac;bx,by=bd;dx,dy=cd
    D1=(ax+bx,ay+by);D2=(cx+dx,cy+dy)
    return [(0,0),(ax,ay),(cx,cy),D1],D2

def collision(masks,ids,xy):
    return max(overlap(masks[ids[i]],masks[ids[j]],xy[j][0]-xy[i][0],xy[j][1]-xy[i][1]) for i in range(4) for j in range(i+1,4))

def base_scores(p,f):
    good=np.isfinite(p[...,0]);raw=np.where(good,p[...,2],-np.inf)
    hi=raw.max(1,keepdims=True);lo=np.where(good,raw,np.inf).min(1,keepdims=True)
    with np.errstate(divide='ignore',invalid='ignore'):
        prior=np.where(hi-lo>1e-8,(raw-lo)/(hi-lo),1.)
    seam=.50*f[...,0]+.35*f[...,1]+.15*f[...,2]
    local_score=.35*prior+.65*seam
    return np.where(good,.60/(1+np.arange(len(p))[:,None]/30)+.40*local_score,-np.inf)

def run(folder,matrix,av,out):
    start=time.monotonic();cv2.setNumThreads(1)
    verify(matrix,'matrix.sha256');verify(av,'placements.sha256')
    with np.load(av/'placements.npz') as z:
        ids=z['ids'];roots=z['roots'];scale=float(z['scale']);tol=float(z['tol']);mi=[list(z['modes']).index(m) for m in MODES]
        P=z['P'][mi,:,:WIDTH].copy();F=z['F'][mi,:,:WIDTH].copy()
    with np.load(matrix/'matrix.npz') as z:
        assert np.array_equal(ids,z['ids']);S=z['S'];D=z['D']
    L=[];R=[];T=[];B=[];masks=[]
    for i,(ident,a) in enumerate(load_images(folder,scale)):
        assert ident==ids[i]
        for im in (a,a[::-1,::-1].copy()):
            masks.append(im[:,:,3]>=128);L.append(profile(im,False));R.append(profile(im,True))
            trans=im.transpose(1,0,2).copy();T.append(profile(trans,False));B.append(profile(trans,True))
    feature,length=zip(*(desc(p) for p in T));feature=np.stack(feature);length=np.array(length)
    @lru_cache(None)
    def down(a):return vertical_options(a,B,T,feature,length)
    min_rows=max(8,int(np.median([m.shape[0] for m in masks])*.15))
    @lru_cache(maxsize=200000)
    def lateral(a,b,l):return offset(R[a],L[b],l,min_rows)
    @lru_cache(maxsize=200000)
    def layout(a,b,l):
        ax=lateral(a,b,l)
        if ax is None:return None,0
        best=None;visits=0
        for c,cx,cy,sc in down(a):
            if c//2==b//2:continue
            for d,dx,dy,sd in down(b):
                visits+=1
                if len({a//2,b//2,c//2,d//2})!=4:continue
                for pk in range(3):
                    if not np.isfinite(S[c,d,pk]):continue
                    lag=int(round(D[c,d,pk]*scale));cdx=lateral(c,d,lag)
                    if cdx is None:continue
                    xy,other=geometry(a,b,c,d,(ax,l),(cx,cy),(dx,dy),(cdx,lag))
                    err=np.abs(np.array(xy[-1])-other)
                    # Penalize inconsistent independently estimated locations in both axes.
                    clos=float(np.exp(-err[0]/4-err[1]/max(4,tol*scale)))
                    if clos<.03:continue
                    coll=collision(masks,(a,b,c,d),xy)
                    if coll>.08:continue
                    # Re-evaluate the independent bottom seam, not just its matrix rank.
                    bottom=seam_score(R[c],L[d],lag,min_rows)
                    value=clos*(.25*sc+.25*sd+.50*bottom)*max(0,1-coll/.08)
                    if best is None or value>best['value']:
                        best=dict(nodes=[a,b,c,d],xy=xy,alternative=other,closure=err.tolist(),collision=coll,value=value,vertical=[sc,sd],bottom=bottom)
        return best,visits
    result={};visits=0;counts={}
    for m,mode in enumerate(MODES):
        rows=[]
        for q,a in enumerate(roots):
            scores=base_scores(P[m,q],F[m,q]);hyp=[]
            for rank in range(WIDTH):
                for h in range(3):
                    if not np.isfinite(P[m,q,rank,h,0]):continue
                    v,pk,s,l=P[m,q,rank,h];v,l=int(v),int(l)
                    best,n=layout(int(a),v,l);visits+=n
                    hyp.append(dict(rank=rank,variant=h,j=v,lag=l,base=float(scores[rank,h]),context=best))
            rows.append(dict(root=int(a),hyp=hyp))
            if q%10==0:print(mode,q,len(roots),round(time.monotonic()-start,1),flush=True)
        result[mode]=rows;counts[mode]=dict(hypotheses=sum(len(r['hyp']) for r in rows),with_layout=sum(h['context'] is not None for r in rows for h in r['hyp']))
    out.mkdir(parents=True,exist_ok=True)
    p=out/'layouts.json';p.write_text(json.dumps(dict(ids=ids.tolist(),scale=scale,tol=tol,roots=roots.tolist(),modes=result,counts=counts,visits=visits,unique_context=layout.cache_info().currsize,vertical_queries=down.cache_info().currsize,elapsed=time.monotonic()-start),separators=(',',':'))+'\n')
    (out/'layouts.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  layouts.json\n')
    print(counts,'visits',visits,'elapsed',round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','matrix','av','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.matrix,a.av,a.out)
