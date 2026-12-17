"""Experimental pools. Whole-page information is used only to assign sheets."""
from itertools import combinations
import numpy as np
from run_s07 import N, SHAPE, SEED
from pool_s08c import mix, partition


def descriptor(page):
    h,w = SHAPE
    a = np.asarray(page, dtype=float)
    a = np.maximum(0,np.median(a)-a)
    grid = a.reshape(h,len(a)//h,w,a.shape[1]//w).mean(axis=(1,3))
    def unit(v):
        return v.ravel()/max(float(np.linalg.norm(v)),1e-12)
    return np.concatenate([unit(grid),unit(grid.mean(0)),unit(grid.mean(1))])/np.sqrt(3)


def whole(x,g):
    r,c = g.shape
    h,w = x.shape[1:]
    return x[g].transpose(0,2,1,3).reshape(r*h,c*w)


def similarities(x,keys):
    f,b = (np.array([descriptor(whole(x,g[:,::-1]^1 if back else g)) for g in keys])
           for back in (False,True))
    return np.maximum(f@f.T + b@b.T, f@b.T + b@f.T)/2


def quality(matrix,groups):
    a,b = np.triu_indices(5,k=1)
    g = np.asarray(groups)
    return matrix[g[...,a],g[...,b]].mean(axis=-1)


def assign(matrix,block,rep):
    n = len(matrix)
    if n%5 or n<10:
        raise ValueError("Expected complete pools")
    rng = np.random.default_rng([SEED,86,block,rep])
    random = rng.permutation(n).reshape(-1,5)
    options = np.array([rng.permutation(n) for _ in range(512)]).reshape(512,-1,5)
    similar = options[quality(matrix,options).mean(1).argmax()]
    return {"random":random,"similar":similar}


def inputs(keys,block,rep,plans):
    order,grids = mix(keys,block,rep)
    for arm,groups in plans.items():
        indices = np.asarray(groups).ravel()
        if sorted(indices.tolist())!=list(range(len(keys))):
            raise ValueError("Not a partition")
        covered = []
        for start,idx,gs in partition([grids[i] for i in indices],5):
            if any((g>=0).sum()!=N-21 for g in gs):
                raise ValueError("Changed damage")
            covered.extend(idx.tolist())
            yield arm,start//5,indices[start:start+5],order[idx],gs
        if sorted(covered)!=list(range(len(order))):
            raise ValueError("Lost images")


def per_pair(matrix,sheets):
    return [float(matrix[i,j]) for i,j in combinations(sheets,2)]
