"""Virtual pairs, scored with and without mixing, using identical loss masks."""
from pathlib import Path
import sys
import numpy as np
from run_s07b import examples
from run_s07 import N,SHAPE
from assemble_s07 import edge_matrices
from duplex_s08 import layouts
from measure_s08 import LEVELS,SEED,included,measure,save


def experiment(names,x,keys,pct,batch):
    rng = np.random.default_rng([SEED,8,int(names[0][:2]),10])
    ids = []
    for i in batch:
        source = int(names[i][:2])
        ids.extend((keys[i].ravel()[included(N,source,pct)]//2).tolist())
    ids = rng.permutation(ids)
    faces = ids*2+rng.integers(2,size=len(ids))
    order = np.column_stack([faces,faces^1]).ravel()
    lookup = np.full(len(x),-1)
    lookup[order] = np.arange(len(order))
    return order,[lookup[keys[i]] for i in batch]


def cases(archive):
    it = examples(archive)
    for first,second in zip(it,it):
        names = [first[0],second[0]]
        x = np.concatenate([first[1],second[1]])
        keys = [first[2],second[2]+2*N]
        yield names,x,keys


def run(archive,dest):
    rows = []
    for names,x,keys in cases(archive):
        full = edge_matrices(x)
        for pct in LEVELS:
            for batch in ([0],[1],[0,1]):
                order,grids = experiment(names,x,keys,pct,batch)
                costs = [m[np.ix_(order,order)] for m in full]
                raw,parts,_ = layouts(costs)
                for method,groups in (("ranked",raw),("cycle",parts)):
                    rows.append(dict(data="D2",pool="solo" if len(batch)==1 else "mixed",
                                batch="+".join(names[i] for i in batch),pct=pct,
                                method=method,**measure(groups,grids)))
    save(dest,"duplex",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
