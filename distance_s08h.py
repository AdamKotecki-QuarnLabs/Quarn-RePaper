"""Control for the number of absent pieces and add three independent fillings."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import sys
from neighbours_s08h import pair,corners,variants
from run_s08h import N,SEED,SHAPE,split_pair,sheet,mix,around,exact,Pool,save
from report_s08f import read


def expand(x,keys,t,b):
    extra=np.concatenate([split_pair(sheet(t,c,0),sheet(t,c,1)) for c in range(40+3*b,43+3*b)])
    order,grids=mix(np.arange(0,6*N,2).reshape(3,*SHAPE),700+t,500+b)
    return np.concatenate([x,extra[order]]),list(keys)+[np.where(g<0,-1,g+len(x)) for g in grids]


def remote(g,r,c,t,b,d):
    y,z=np.indices(g.shape)
    possible=g[(g>=0)&(abs(y-r)+abs(z-c)>=3)]//2
    gen=np.random.default_rng([SEED,89,t,b,d,r,c])
    return tuple(map(int,gen.choice(possible,2,replace=False)))


def task(job):
    t,k,folder,source=job
    x,keys=pair(t,k)
    planned=list(corners(keys))
    old=read(source/f"corners_{t}_{k}.csv")
    if len(old)!=len(planned):
        raise ValueError("Missing cases")
    records=[]
    for n in (2,5):
        if n==5:
            x,keys=expand(x,keys,t,k)
        pool=Pool(x,limit=3)
        cache,verified={},set()
        for i,(doc,r,c,dx,dy) in enumerate(planned):
            a,b=keys[doc],keys[1-doc]
            if n==2:
                rec={key:int(value) for key,value in old[i].items()}
                if tuple(rec[z] for z in ("doc","row","col","dx","dy"))!=planned[i]:
                    raise ValueError("Different plan")
                records.append(rec)
            rec=records[i]
            away=tuple(sorted((int(a[r,c])//2,*remote(b,r,c,t,k,doc))))
            options={"far"+str(n):away}
            if n==5:
                options["near5"]=variants(a,b,r,c,dx,dy)[-1]
            for arm,drop in options.items():
                if len(set(drop))!=3:
                    raise ValueError("Unmatched number of missing tiles")
                if drop not in cache:
                    cache[drop]=pool.solve(drop)
                links=around(cache[drop],a,r,c)
                count=sum(links[j]==b[r,c] for j in (int(dx>0),2+int(dy>0)))
                if (not i or count==2) and drop not in verified:
                    if exact(x,drop)!=cache[drop]:
                        raise ValueError("Reference mismatch")
                    verified.add(drop)
                rec[arm]=int(count)
        print(t,k,n,len(cache),len(verified),flush=True)
        del pool
    save(folder/f"distance_{t}_{k}.csv",records)


def run(source,dest,workers=5):
    dest=Path(dest)
    dest.mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(workers)) as executor:
        list(executor.map(task,[(t,b,dest,Path(source)) for b in range(4) for t in range(5)]))


if __name__=="__main__":
    run(*sys.argv[1:])
