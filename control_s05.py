"""Additional diagnostics defined after the primary comparison."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.sparse.csgraph import connected_components
from solve_s05 import solve
from run_s05 import truth, shuffle_ids


def groups(pred,y):
    # A single false link invalidates the entire component for this metric.
    n = y.shape[1]
    d,i = np.where(pred>=0)
    adj = np.zeros((n,n),dtype=bool)
    adj[i,pred[d,i]] = True
    count,labels = connected_components(adj,directed=False)
    sizes = np.bincount(labels,minlength=count)
    bad = np.unique(labels[np.where((pred>=0)&(pred!=y))[1]])
    clean = sizes.copy()
    clean[bad] = 0
    return np.array([n, (sizes>=2).sum(),len(bad),sum(clean[clean>=2]),
                     sum(clean[clean>=4]),max(clean.max(),1)])


def verified_rhombi(pred):
    # A,B,C,D are arranged as left, upper, lower, right.
    out = np.full_like(pred,-1)
    for i,(b,c) in enumerate(pred.T):
        if b<0 or c<0 or b==c:
            continue
        j = pred[1,b]
        if j>=0 and j==pred[0,c] and j!=i:
            out[:,i] = b,c
            out[1,b] = out[0,c] = j
    return out


def controls(root,group):
    rng = np.random.default_rng(20261216)
    records = {name:[] for name in ("geo","strict","geo4","strict4")}
    exact = hits = wrong_key = total = 0
    diffs = []
    for path in sorted(Path(root).glob(group+"_*.npy")):
        page = path.stem.split("_")[1]
        s = np.load(path,allow_pickle=False)
        n = s.shape[-1]
        y, m = truth(shuffle_ids(group,page,n))
        a = solve(s,30)
        b = solve(s,5)
        for key in records:
            pred = verified_rhombi(a[key[:-1]]) if key.endswith("4") else a[key]
            records[key].append(np.r_[groups(pred,y), ((pred>=0)&(pred==y)).sum(),
                                      ((pred>=0)&(pred!=y)).sum(), (y>=0).sum()])
        pred = a["joint"]
        perm = rng.permutation(n)
        other = solve(s[:,perm][:,:,perm],30)["joint"]
        mapped = np.where(other<0,-1,perm[other])[:,np.argsort(perm)]
        exact += int(np.array_equal(mapped,pred))
        hits += int((mapped[:,m]==y[:,m]).sum())
        scrambled, test = truth(rng.permutation(n))
        wrong_key += int((pred[:,test]==scrambled[:,test]).sum())
        total += int(2*m.sum())
        diffs.append([(pred[:,m]==y[:,m]).sum()-(b["joint"][:,m]==y[:,m]).sum(),2*m.sum()])
    n = len(diffs)
    data = np.array(diffs)
    resamples = data[rng.integers(n,size=(5000,n))].sum(1)
    out = dict(pages=n,contacts=total,unchanged_pages=exact,permuted_hits=hits,
               wrong_key_hits=wrong_key, gain30_vs5_pp=round(100*int(data[:,0].sum())/total,4),
               gain_ci95=np.quantile(100*resamples[:,0]/resamples[:,1],[.025,.975]).round(4).tolist())
    for method,rows in records.items():
        vals = np.array(rows)
        out[method] = dict(zip(("pieces","groups_ge2","corrupt_groups","pieces_clean_ge2","pieces_clean_ge4"),
                               map(int,vals[:,:5].sum(0))))
        out[method]["median_largest_clean"] = float(np.median(vals[:,5]))
        hits,errors,valid = map(int,vals[:,6:].sum(0))
        out[method].update(hits=hits,errors=errors,valid=valid,
                           precision_pct=round(100*hits/max(1,hits+errors),4),
                           recall_pct=round(100*hits/valid,4))
    return out


if __name__=="__main__":
    print(json.dumps({g:controls(sys.argv[1],g) for g in ("D3","D2")},indent=2))
