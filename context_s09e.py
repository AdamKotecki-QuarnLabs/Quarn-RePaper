"""Blind context on physical fragments. No page positions or anchor lists."""
import csv, sys, hashlib
from pathlib import Path
import numpy as np
from paper_s09d import parts, lateral, ends, ranking

OUT=Path(__file__).parent/'docs/S09e'
def images(folder):
    pieces=list(parts(folder))
    rng=np.random.default_rng(611)
    seq=[pieces[k][1][::-1,::-1] if rng.integers(2) else pieces[k][1] for k in rng.permutation(len(pieces))]
    return [v for im in seq for v in (im,im[::-1,::-1])]

def matrix(imgs):
    s,l=lateral(imgs)
    # End depth relative to pixel 0. Both candidate ends are pointing down.
    d=np.array([np.median(len(im)-1-(im[::-1,19:78,3]>0).argmax(0))+.5 for im in imgs])
    return ranking(s[0]), l[0].astype(float), ranking(ends(imgs)), d, np.array(list(map(len,imgs)))

def rows(x,lag,y):
    opts=[]
    for sides,score in [('RL',x),('BT',y)]:
        for i,row in enumerate(score):
            seen=set()
            for j in np.argsort(-row,kind='stable'):
                if not np.isfinite(row[j]):break
                if j//2 in seen:continue
                seen.add(j//2)
                opts.append(dict(src=i//2+1,dst=int(j//2)+1,side=sides[i%2],turn=int(i%2^j%2^(sides=='BT')),
                    lag=int(lag[i,j]) if sides=='RL' else '',score=round(float(row[j]),6),side_rank=len(seen)))
                if len(seen)==5:break
    seen={}
    for r in sorted(opts,key=lambda r:(r['side_rank'],-r['score'])):
        u=seen.setdefault(r['src'],set());r['rank']=0
        if len(u)<5 and r['dst'] not in u:
            u.add(r['dst']);r['rank']=len(u)
    return opts

def write(path,items):
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=items[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(items)

def neighbors(x,lag,h,side):
    # Right of the upper piece A, or left of it. Destination top relative to A.
    m,t=(x,lag) if side==1 else (x.T.copy(),-lag.T)
    ids=np.argsort(-m,axis=1,kind='stable')[:,:8]
    mutual=np.argmax(m,axis=0)[ids]==np.arange(len(m))[:,None]
    mutual[:,1:]=False
    v=np.take_along_axis(m,ids,axis=1)
    return ids,np.take_along_axis(t,ids,axis=1),v,mutual&np.isfinite(v)

def apply(x,lag,y,d,h,kind='fixed',trace=False):
    n=len(x);b=np.arange(n)^1
    # Position of B relative to A, with B turned so that its tested end faces up.
    offset=d[:,None]+(d-h)[None,:]
    support=np.zeros_like(y);evidence={}
    for side in [1,-1]:
        ids,t,v,mut=neighbors(x,lag,h,side)
        # Filter to plausible short pairs before evaluating all 8 x 8 contexts.
        top=np.argsort(-y,axis=1,kind='stable')[:,:32]
        mask=np.zeros_like(y,dtype=bool);np.put_along_axis(mask,top,True,axis=1)
        mask|=mask.T.copy()
        pairs=np.argwhere(mask & np.isfinite(y))
        for p in np.array_split(pairs,8):
            a,c=p.T
            k1=ids[a,:,None];k2=ids[b[c],None,:]
            v1=v[a,:,None];v2=v[b[c],None,:]
            ok=(k1//2!=c[:,None,None]//2)&(k2//2!=a[:,None,None]//2)
            ok&=np.isfinite(v1)&np.isfinite(v2)
            if kind=='fixed':
                ok&=mut[a,:,None]|mut[b[c],None,:]
            # D starts where B starts plus its predicted displacement to the side.
            pos=offset[a,c,None,None]+t[b[c],None,:]-t[a,:,None]
            if kind=='bridge':
                ok&=k1==k2
                err=np.abs(pos);other=0.
            else:
                ok&=(k1//2!=k2//2)
                err=np.abs(pos-offset[k1,b[k2]])
                other=y[k1,b[k2]]
                ok&=other>=-3.6
            conf=lambda q:np.clip((q+3.6)/5.5,0,1)
            val=(3.4*np.sqrt(conf(v1)*conf(v2))*np.exp(-.5*(err/13)**2))
            if kind!='bridge':val*=conf(other)
            val=np.where(ok&(err<=32),val,0)
            win=val.reshape(len(a),-1).argmax(1)
            score=val.reshape(len(a),-1).max(1)
            support[a,c]+=score
            if trace:
                for m in np.flatnonzero(score>.001):
                    f,g=divmod(win[m],8)
                    evidence[int(a[m]),int(c[m]),side]=(int(k1[m,f,0]),int(k2[m,0,g]),
                        round(float(score[m]),4),round(float(err[m,f,g]),2),
                        int(mut[a[m],f]),int(mut[b[c[m]],g]))
    return y+np.maximum(support,support.T),evidence

def permute(h,rng):
    # Preserve piece length strata and the upright / half-turn relation.
    idx=np.arange(len(h)//2)
    for group in np.array_split(np.argsort(h[::2],kind='stable'),10):
        idx[group]=rng.permutation(group)
    return (2*idx[:,None]+np.arange(2)).ravel()

def run(folder,work):
    x,lag,y,d,h=matrix(images(folder))
    np.savez(work/'matrix.npz',x=x,lag=lag,y=y,d=d,h=h)
    base=work/'replay.csv'
    write(base,rows(x,lag,y))
    print('S09d replay',hashlib.sha256(base.read_bytes()).hexdigest(),flush=True)
    for mode in ('fixed','wide','bridge'):
        mat,ev=apply(x,lag,y,d,h,mode,True)
        opts=rows(x,lag,mat)
        write(OUT/(mode+'.csv'),opts)
        idx=[]
        for r in opts:
            if r['side'] not in 'BT':continue
            i=(r['src']-1)*2+int(r['side']=='T');j=(r['dst']-1)*2+((i%2)^1^r['turn'])
            for a,c in [(i,j),(j,i)]:
                for s in (-1,1):
                    if (a,c,s) in ev:
                        k,l,val,err,u,v=ev[a,c,s]
                        idx.append(dict(a=a,b=c,side=s,c=k,d=l,value=val,error=err,ac=u,bd=v))
        if idx:write(OUT/(mode+'_evidence.csv'),list({tuple(t.values()):t for t in idx}.values()))
        print(mode,len(idx),flush=True)

if __name__=='__main__': run(*map(Path,sys.argv[1:]))
