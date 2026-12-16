"""Strip test on real mask contours, no ink or file labels in inference."""
import sys
import json
import zipfile
import numpy as np
from features_s04 import ROOT,digest
from run_s02b import load_masks,similarity
from assemble_s07 import mutual
from measure_s08 import LEVELS,SEED,included,measure,save


def matrix(x):
    scores = np.vstack([similarity(x[k:k+16,1],x[:,0]) for k in range(0,len(x),16)])
    np.fill_diagonal(scores,-np.inf)
    return scores


def chains(scores,threshold):
    links = sorted(((-scores[i,j],int(i),int(j)) for i,j in mutual(-scores)
                    if scores[i,j]>=threshold))
    succ,pred = {},{}
    for _,a,b in links:
        end = b
        while end in succ:
            end = succ[end]
        if end!=a:
            succ[a],pred[b] = b,a
    parts = []
    for i in range(len(scores)):
        if i not in pred:
            p = [(0,0,i*2)]
            while i in succ:
                i = succ[i]
                p.append((0,len(p),2*i))
            parts.append(p)
    return parts


def samples(z,group):
    paths = {}
    for name in sorted(z.namelist()):
        if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
            paths.setdefault(name.split("/")[3],[]).append(name)
    for batch in np.random.default_rng(SEED).permutation(sorted(paths)).reshape(-1,10):
        pages = []
        for name in batch:
            strips = load_masks(z,paths[name])
            def crop(f):
                start = (f.shape[-1]-600)//2
                if start<0:
                    raise ValueError("Short mask")
                return f[:,start:start+600]
            pages.append(np.stack([crop(f) for f in strips]))
        yield batch.tolist(),pages


def run_batch(group,names,pages):
    sizes = list(map(len,pages))
    offsets = np.cumsum([0]+sizes)
    rng = np.random.default_rng([SEED,8,int(names[0][1:]),7])
    order = rng.permutation(sum(sizes))
    scores = matrix(np.concatenate(pages)[order])
    inv = np.argsort(order)
    for pct in LEVELS:
        left = [included(n,int(name[1:]),pct) for n,name in zip(sizes,names)]
        for pool,batches in (("mixed",[range(len(names))]),("solo",[[i] for i in range(len(names))])):
            for batch in batches:
                ids = np.sort(np.concatenate([inv[offsets[i]+left[i]] for i in batch]))
                lookup = np.full(len(inv),-1)
                lookup[order[ids]] = 2*np.arange(len(ids))
                grids = [lookup[offsets[i]:offsets[i+1]][None,:] for i in batch]
                for method,threshold in (("mutual",-np.inf),("gate",0.5)):
                    parts = chains(scores[np.ix_(ids,ids)],threshold)
                    yield dict(data=group,pool=pool,batch="+".join(names[i] for i in batch),
                               pct=pct,method=method,**measure(parts,grids))


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    rows = []
    with zipfile.ZipFile(archive) as z:
        for group in ("D2","D3"):
            for names,pages in samples(z,group):
                rows.extend(run_batch(group,names,pages))
    save(dest,"strips",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
