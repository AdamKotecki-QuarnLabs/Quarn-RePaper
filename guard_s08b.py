"""Post-hoc sensitivity and five new loss masks. Same source documents."""
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
from run_s08b import sample,ROOT,digest,SEED,measure,visible,reference,save
from context_s08b import scores,edge_matrices,layouts,grow,proposals
from stress_s08b import damage


def guarded(dice,base):
    extra = [e for e in proposals(dice) if dice[e[0]][e[1],e[2]]<=0.25]
    return grow(len(dice[0])//2,base,extra)


def trial(args):
    archive,data,first = args
    name,x,keys = sample(archive,data,first,0)
    base = edge_matrices(x)
    dice = [next(scores(x,axis,(1,))) for axis in (0,1)]
    rows = []
    for rep in [0,1,2,3,5,6,7,8,9]:
        if rep==0:
            _,small,grids = sample(archive,data,first,10)
            c = edge_matrices(small)
            d = [next(scores(small,axis,(1,))) for axis in (0,1)]
        else:
            order,grids = damage(keys,rep,np.random.default_rng([SEED,81,first,rep]))
            idx = np.ix_(order,order)
            c,d = [m[idx] for m in base],[m[idx] for m in dice]
        _,parts,links = layouts(c)
        more,_ = grow(len(c[0])//2,links,proposals(d))
        guard,_ = guarded(d,links)
        truth = reference(grids)[1]
        old = set().union(*(visible(p) for p in parts))
        for method,out in [("s08",parts),("w1",more),("guard",guard)]:
            now = set().union(*(visible(p) for p in out))
            if not old<=now:
                raise ValueError("Original contact lost")
            pool = "original" if not rep else ("prior" if rep<4 else "new")
            rows.append(dict(data=data,pool=pool,batch=f"{rep}:{name}",
                             pct=10,method=method,**measure(out,grids),
                             new_ok=len((now-old)&truth),new_wrong=len(now-old-truth)))
    return rows


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    jobs = [(archive,a,i) for a,n in [("D3",100),("D2",20)] for i in range(1,n+1,4)]
    with ProcessPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(trial,jobs) for r in batch]
    save(dest,"guard",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
