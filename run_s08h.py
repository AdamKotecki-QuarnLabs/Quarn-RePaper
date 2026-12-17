"""Paired interventions on previously unseen form contents, with S08c as reference."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from forms_s08f import sheet,split_pair,SHAPE,N,SEED
from pool_s08c import mix,partition
from run_s08c import save
from cache_s08h import Pool
from decide_s08c import reconstruct
from faces_s08d import reverse
from group_s08c import contacts
from measure_s08 import reference

ARMS=("both","own","foreign","neither")


def source(template,batch):
    pages=[split_pair(sheet(template,c,0),sheet(template,c,1))
           for c in range(10+5*batch,15+5*batch)]
    order,keys=mix(np.arange(0,2*N*5,2).reshape(5,*SHAPE),500+template,300+batch)
    return np.concatenate(pages)[order],keys


def subset(x,keys,n):
    if n==5:
        return x,keys
    if n!=2:
        raise ValueError(n)
    ix=np.sort(np.concatenate([g[g>=0]//2 for g in keys[:2]]))
    ix=np.column_stack([2*ix,2*ix+1]).ravel()
    lookup=np.full(len(x)+1,-1)
    lookup[ix]=np.arange(len(ix))
    return x[ix],[lookup[g] for g in keys[:2]]


def targets(keys):
    for doc in range(2):
        a,b=keys[doc],keys[1-doc]
        for r in range(1,len(a)-1):
            for c in range(1,a.shape[1]-1):
                if min(a[r,c],b[r,c],a[r-1,c],a[r+1,c],a[r,c-1],a[r,c+1])>=0:
                    yield doc,r,c


def exact(x,removed):
    ids=np.array([i for i in range(len(x)) if i//2 not in removed])
    groups,_,_=reconstruct(x[ids])
    return {(a,int(ids[i]),int(ids[j])) for a,i,j in contacts(groups)}


def orient(edges):
    links={}
    for e in edges:
        for a,i,j in (e,reverse(e)):
            links[a,i,1]=j
            links[a,j,0]=i
    if len(links)!=4*len(edges):
        raise ValueError("Port collision")
    return links


def around(edges,g,r,c):
    links=orient(edges)
    return [links.get(key,-1) for key in [(0,g[r,c-1],1),(0,g[r,c+1],0),
                                          (1,g[r-1,c],1),(1,g[r+1,c],0)]]


def classify(peers,own,other):
    winners=(set(peers[:2])&set(peers[2:]))-{-1}
    if not winners:
        return "open" if max(peers)<0 else "partial"
    if len(winners)>1:
        return "conflict"
    winner=next(iter(winners))
    return "own" if winner==own else ("foreign" if winner==other else "other")


def run_pool(x,keys,template,batch,planned,folder):
    n=len(keys)
    pool=Pool(x)
    cache={}
    checks=[]
    def get(removed,verify=False):
        if removed not in cache:
            cache[removed]=pool.solve(removed)
        result=cache[removed]
        if verify and removed not in verified:
            if exact(x,removed)!=result:
                raise ValueError(("S08c differed",template,batch,n,removed))
            verified.add(removed)
            checks.append(dict(template=template,batch=batch,size=n,
                               excluded=" ".join(map(str,removed)),edges=len(result)))
        return result
    verified=set()
    owner,truth,_=reference(keys)
    rows=[]
    for number,(doc,r,c) in enumerate(planned):
        g=keys[doc]
        a,b=int(g[r,c]),int(keys[1-doc][r,c])
        same=int(np.array_equal(x[a],x[b]) and np.array_equal(x[a^1],x[b^1]))
        masks=[(),(b//2,),(a//2,),tuple(sorted((a//2,b//2)))]
        for arm,removed in zip(ARMS,masks):
            result=get(removed,batch==0 and number==0)
            peers=around(result,g,r,c)
            state=classify(peers,a,b)
            if state=="foreign":
                get(removed,True)
            if any(p>=0 and p//2 in removed for p in peers):
                raise ValueError("Unavailable tile")
            baseline=get(())
            common={e for e in baseline&truth if e[1]//2 not in removed and e[2]//2 not in removed}
            rows.append(dict(template=template,batch=batch,size=n,doc=doc,row=r,col=c,
                             same=same,arm=arm,state=state,own=peers.count(a),foreign=peers.count(b),
                             open=peers.count(-1),other=sum(p not in (-1,a,b) for p in peers),
                             lost=len(common-result),gain=len((result&truth)-baseline),
                             correct=len(result&truth),cross=sum(owner[i//2]!=owner[j//2] for _,i,j in result)))
    stem=f"{template}_{batch}_{n}"
    save(folder/f"attempts_{stem}.csv",rows)
    if checks:
        save(folder/f"checks_{stem}.csv",checks)
    return len(planned),len(cache),len(checks),sum(r["state"]=="foreign" for r in rows)


def task(job):
    template,batch,folder=job
    x,keys=source(template,batch)
    planned=list(targets(keys))
    for n in (2,5):
        data,gs=subset(x,keys,n)
        if planned!=list(targets(gs)):
            raise ValueError("Unpaired positions")
        print(template,batch,n,*run_pool(data,gs,template,batch,planned,folder),flush=True)


def run(folder,workers=4):
    dest=Path(folder)
    dest.mkdir(exist_ok=False,parents=True)
    jobs=[(t,b,dest) for b in range(4) for t in range(5)]
    with ProcessPoolExecutor(int(workers)) as executor:
        list(executor.map(task,jobs))


if __name__=="__main__":
    run(*sys.argv[1:])
