"""Reshuffle duplex pairings without retaining original pairs."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from run_s08e import ROOT, N, sample, digest, mix, partition, evaluate
from run_s07 import SEED
from run_s08c import save


def reassign(x,keys,first,rep):
    rng = np.random.default_rng([SEED,85,first,rep])
    order = np.arange(2*len(keys))
    for _ in range(1000):
        rng.shuffle(order)
        if np.all(order[::2]//2 != order[1::2]//2):
            break
    else:
        raise ValueError("No valid permutation")
    pages = [g for k in keys for g in (k,k[:,::-1]^1)]
    idx = np.concatenate([np.stack((pages[a],pages[b][:,::-1]),axis=-1).ravel()
                          for a,b in order.reshape(-1,2)])
    if not np.array_equal(np.sort(idx),np.arange(len(x))):
        raise ValueError("Lost source pixels")
    grids = np.arange(0,len(x),2).reshape(len(keys),*keys[0].shape)
    return x[idx],grids,order+first


def original(signature,ids,cols):
    def position(value):
        d,r,c,f = map(int,value.split("."))
        return f"{ids[2*d+f]}.{r}.{cols-1-c if f else c}"
    mapped = []
    for edge in signature.split("|"):
        axis,pair = edge.split(":")
        i,j = pair.split("-")
        a,b = position(i),position(j)
        mapped.append(axis+":"+"-".join(sorted([a,b])))
    return "|".join(sorted(mapped))


def trial(job):
    archive,data,first,rep = job
    pages,keys = [],[]
    for i in range(first,first+20,4):
        _,x,gs = sample(archive,data,i,0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    paired,grids,plan = reassign(np.concatenate(pages),keys,first,rep)
    order,keys = mix(grids,first,rep)
    batches,results = [],[]
    for size in (2,5):
        for start,idx,gs in partition(keys,size):
            meta = dict(stage="remix",data=data,rep=rep,pool=size,first=first+2*start)
            batch,rows = evaluate(paired[order[idx]],gs,meta)
            ids = plan[2*start:2*(start+size)]
            batch["sources"] = " ".join(map(str,ids))
            for r in rows:
                if r["signature"]:
                    r["signature"] = original(r["signature"],ids,gs[0].shape[1])
            batches.append(batch)
            results.extend(rows)
    return batches,results


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    jobs = [(archive,"D2",1,r) for r in range(64,84)]
    jobs += [(archive,"D3",first,r) for r in range(64,67) for first in range(1,101,20)]
    batches,rows = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,(a,b) in enumerate(pool.map(trial,jobs),1):
            batches.extend(a)
            rows.extend(b)
            print(i,flush=True)
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/"batches.csv",batches)
    save(dest/"queues.csv",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
