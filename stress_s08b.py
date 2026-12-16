"""Paired sensitivity to three new missing sets and one rectangular hole."""
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
from run_s08b import sample,ROOT,digest,SEED,SHAPE,N,measure,visible,reference,save
from context_s08b import scores,edge_matrices,layouts,grow,proposals


def damage(grids,rep,rng):
    kept = []
    for grid in grids:
        if rep==4:
            mask = np.ones(SHAPE,bool)
            i = rng.integers(SHAPE[0]-3+1)
            j = rng.integers(SHAPE[1]-7+1)
            mask[i:i+3,j:j+7] = False
            keep = grid[mask]
        else:
            keep = grid.ravel()[rng.permutation(N)[21:]]
        kept.extend((keep//2).tolist())
    face = 2*rng.permutation(kept)+rng.integers(2,size=len(kept))
    order = np.column_stack([face,face^1]).ravel()
    lookup = np.full(4*N,-1)
    lookup[order] = np.arange(len(order))
    return order,[lookup[g] for g in grids]


def trial(args):
    archive,data,first = args
    name,x,keys = sample(archive,data,first,0)
    base = edge_matrices(x)
    dice = [next(scores(x,axis,(1,))) for axis in (0,1)]
    rows = []
    for rep in range(1,5):
        order,grids = damage(keys,rep,np.random.default_rng([SEED,81,first,rep]))
        idx = np.ix_(order,order)
        _,parts,links = layouts([m[idx] for m in base])
        more,_ = grow(len(order)//2,links,proposals([m[idx] for m in dice]))
        truth = reference(grids)[1]
        old = set().union(*(visible(p) for p in parts))
        for method,out in [("s08",parts),("w1",more)]:
            now = set().union(*(visible(p) for p in out))
            if not old<=now:
                raise ValueError("Original contact lost")
            rows.append(dict(data=data,pool="hole" if rep==4 else f"random{rep}",batch=name,
                             pct=10,method=method,**measure(out,grids),
                             new_ok=len((now-old)&truth),new_wrong=len(now-old-truth)))
    return rows


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    jobs = [(archive,a,i) for a,n in [("D3",100),("D2",20)] for i in range(1,n+1,4)]
    with ProcessPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(trial,jobs) for r in batch]
    save(dest,"stress",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
