"""Secondary paired intervention. Remove two potential competitors for the donor's edges."""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import sys
import numpy as np
from run_s08h import SEED,N,SHAPE,split_pair,sheet,mix,targets,around,exact,Pool,save
from pool_s08c import partition
from run_s08g import load

STATES=("intact","no_x","no_y","neither")


def pair(t,b):
    x=np.concatenate([split_pair(sheet(t,c,0),sheet(t,c,1)) for c in (30+2*b,31+2*b)])
    order,keys=mix(np.arange(0,4*N,2).reshape(2,*SHAPE),600+t,400+b)
    return x[order],keys


def corners(keys):
    for d,r,c in targets(keys):
        a,b=keys[d],keys[1-d]
        for dx,dy in product([-1,1],repeat=2):
            if min(a[r+dy,c+dx],b[r,c+dx],b[r+dy,c])>=0:
                yield d,r,c,dx,dy


def variants(a,b,r,c,dx,dy):
    own,x,y=(int(t)//2 for t in (a[r,c],b[r,c+dx],b[r+dy,c]))
    return [(own,),(own,x),(own,y),tuple(sorted((own,x,y)))]


def task(job):
    t,k,folder=job
    x,keys=pair(t,k)
    planned=list(corners(keys))
    cache,checked={},set()
    pool=Pool(x,limit=3)
    records=[]
    for i,(doc,r,c,dx,dy) in enumerate(planned):
        a,b=keys[doc],keys[1-doc]
        rec=dict(template=t,batch=k,doc=doc,row=r,col=c,dx=dx,dy=dy)
        for arm,drop in zip(STATES,variants(a,b,r,c,dx,dy)):
            if drop not in cache:
                cache[drop]=pool.solve(drop)
            links=around(cache[drop],a,r,c)
            n=sum(links[j]==b[r,c] for j in (int(dx>0),2+int(dy>0)))
            if (not i or n==2) and drop not in checked:
                if exact(x,drop)!=cache[drop]:
                    raise ValueError("Reference mismatch")
                checked.add(drop)
            rec[arm]=int(n)
        records.append(rec)
    save(folder/f"corners_{t}_{k}.csv",records)
    meta=dict(template=t,batch=k,corners=len(records),unique=len(cache),verified=len(checked))
    print(*meta.values(),sum(r["neither"]==2 for r in records),flush=True)
    return meta


def control(folder):
    x,keys=load(None,"forms_new",1)
    order,grids=mix(keys,401,219)
    start,idx,gs=next(z for z in partition(grids,5) if z[0]==15)
    base=order[idx]
    a,b=keys[16],keys[17]
    original,donor,top,right=map(int,[a[7,9],b[7,9],b[6,9],b[7,10]])
    if donor not in base or set([top,right,original])&set(base):
        raise ValueError("Wrong missing pattern")
    rows=[]
    for restore,keep,up,side in [(0,1,0,0),(0,0,0,0),(1,1,0,0),(1,0,0,0),
                                 (0,1,1,0),(0,1,0,1),(0,1,1,1)]:
        ids=base if keep else base[base//2!=donor//2]
        for flag,t in [(restore,original),(up,top),(side,right)]:
            if flag:
                ids=np.r_[ids,t,t^1]
        lookup=np.full(len(x),-1)
        lookup[ids]=np.arange(len(ids))
        edges=exact(x[ids],())
        result=around(edges,lookup[a],7,9)
        peers=[int(ids[j]) if j>=0 else -1 for j in result]
        rows.append(dict(original=restore,foreign=keep,top=up,right=side,
                         own_links=peers.count(original),foreign_links=peers.count(donor),
                         **dict(zip(("left_id","right_id","up_id","down_id"),peers))))
    from report_s08f import read
    old=read(Path(__file__).parent/"docs/S08g/restoration.csv")
    if any(str(new[k])!=ref[k] for new,ref in zip(rows,old) for k in
           ("original","foreign","own_links","foreign_links")):
        raise ValueError("Known case changed")
    save(folder/"control.csv",rows)


def run(folder,workers=5):
    dest=Path(folder)
    dest.mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(workers)) as executor:
        rows=list(executor.map(task,[(t,b,dest) for b in range(4) for t in range(5)]))
    save(dest/"runs.csv",rows)
    control(dest)


if __name__=="__main__":
    run(*sys.argv[1:])
