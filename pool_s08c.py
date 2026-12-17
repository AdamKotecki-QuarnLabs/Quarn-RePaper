"""Additional paired control. Same retained images and face choices for two vs five pages."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import json
import numpy as np
from run_s08b import sample,ROOT,digest,SEED,N,measure,reference
from group_s08c import prepare,contacts,features
from context_s08b import scores,edge_matrices
from decide_s08c import choose
from run_s08c import save


def mix(keys,first,rep):
    rng = np.random.default_rng([SEED,82,first,rep])
    ids = np.concatenate([g.ravel()[rng.permutation(N)[21:]]//2 for g in keys])
    faces = 2*rng.permutation(ids)+rng.integers(2,size=len(ids))
    order = np.column_stack([faces,faces^1]).ravel()
    lookup = np.full(2*N*len(keys),-1)
    lookup[order] = np.arange(len(order))
    return order,[lookup[g] for g in keys]


def partition(grids,size):
    if len(grids)%size:
        raise ValueError("Unequal partitions")
    for start in range(0,len(grids),size):
        group = grids[start:start+size]
        ids = np.sort(np.concatenate([g[g>=0]//2 for g in group]))
        idx = np.column_stack([2*ids,2*ids+1]).ravel()
        lookup = np.full(2*len(grids)*N+1,-1)
        lookup[idx] = np.arange(len(idx))
        yield start,idx,[lookup[g] for g in group]


def trial(job):
    archive,data,first,rep = job
    pages,keys = [],[]
    for i in range(first,first+20,4):
        _,x,gs = sample(archive,data,i,0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    order,grids = mix(keys,first,rep)
    all_images = np.concatenate(pages)[order]
    rows = []
    for size in (2,5):
        for start,idx,truth_grids in partition(grids,size):
            x = all_images[idx]
            costs = edge_matrices(x)
            d = [next(scores(x,a,(1,))) for a in range(2)]
            old,base,full,links,raw,_ = prepare(costs,d)
            groups = list(features(x,old,full,links,raw,d))
            picked,audit = choose(old,full,groups)
            truth = reference(truth_grids)[1]
            orig = contacts(old)
            for tag,out in (("s08",old),("w1",full),("group",picked)):
                now = contacts(out)
                if not orig<=now:
                    raise ValueError("Lost baseline")
                changes = [r for r in audit if tag=="w1" or (tag=="group" and not r["refused"])]
                rows.append(dict(data=data,rep=rep,pool=size,first=first+2*start,method=tag,
                                 **measure(out,truth_grids),new_ok=len((now-orig)&truth),
                                 new_wrong=len(now-orig-truth),extensions=len(changes),
                                 failed=sum(bool(set(r["new"])-truth) for r in changes)))
    return rows


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    jobs = [(archive,a,i,r) for a,n in [("D3",100),("D2",20)]
            for r in range(1,4) for i in range(1,n+1,20)]
    with ProcessPoolExecutor(3) as pool:
        rows = [r for batch in pool.map(trial,jobs) for r in batch]
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/"pool.csv",rows)
    summary = {}
    for r in rows:
        key = f'{r["data"]}/{r["pool"]}/{r["method"]}'
        sums = summary.setdefault(key,{})
        for k,v in r.items():
            if k not in ("data","rep","pool","first","method"):
                sums[k] = sums.get(k,0)+int(v)
    (dest/"pool.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
