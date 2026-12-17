"""Produce anonymous inputs and evaluate both arms against the same key."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from pools_s08f import similarities, assign, inputs, per_pair
from run_s08e import ROOT, N, sample, digest, evaluate
from run_s08c import save
from report_s08e import budget

BLOCKS = {"D2":(2,1,20,20),"D3a":(3,1,50,10),"D3b":(3,51,50,10)}
METHODS = ("vote","combined","largest","similarity")
CACHE = {}


def sources(archive,name):
    if name=="forms":
        from forms_s08f import forms
        return forms()
    corpus,first,count,_ = BLOCKS[name]
    chunks,keys = [],[]
    # sample() loads four consecutive scans. For a final single pair,
    # take the second pair of the overlapping quartet, avoiding copies.
    for i in range(first,first+count,4):
        last = i+3>=first+count
        _,x,gs = sample(archive,"D"+str(corpus),i-2 if last else i,0)
        for g in (gs[-1:] if last else gs):
            idx = np.stack((g,g^1),axis=-1).ravel()
            keys.append(np.arange(0,2*N,2).reshape(g.shape)+len(chunks)*2*N)
            chunks.append(x[idx])
    if len(keys)*2!=count:
        raise ValueError("Bad block")
    return np.concatenate(chunks),keys


def encode(sig,ids):
    def pos(t):
        k,rest = t.split(".",1)
        return str(ids[int(k)])+"."+rest
    out = []
    for e in sig.split("|") if sig else []:
        axis,pair = e.split(":")
        a,b = map(pos,pair.split("-"))
        def flip(t):
            p,f = t.rsplit(".",1)
            return p+"."+str(1-int(f))
        alt = (flip(b),flip(a)) if axis=="0" else (flip(a),flip(b))
        out.append(axis+":"+"-".join(min((a,b),alt)))
    return "|".join(sorted(out))


def collisions(x,gs):
    seen = {}
    for d,g in enumerate(gs):
        for t in g[g>=0]:
            key = tuple(sorted(hashlib.sha256(x[i].tobytes()).digest() for i in (t,t^1)))
            seen.setdefault(key,[]).append(d)
    return sum(len(docs) for docs in seen.values() if len(set(docs))>1)


def trial(job):
    archive,name,rep = job
    block = {"D2":201,"D3a":301,"D3b":351,"forms":401}[name]
    if (archive,name) not in CACHE:
        CACHE.clear()
        x,keys = sources(archive,name)
        CACHE[archive,name] = x,keys,similarities(x,keys)
    x,keys,matrix = CACHE[archive,name]
    if name=="forms":
        from forms_s08f import groups
        plans = groups(rep)
        first = 1
    else:
        plans = assign(matrix,block,rep)
        first = (BLOCKS[name][1]+1)//2
    batches,issues = [],[]
    for arm,k,sheets,idx,gs in inputs(keys,block,rep,plans):
        ids = sheets+first
        images = x[idx]
        meta = dict(stage=name,rep=rep,arm=arm,pool=k+1)
        batch,rows = evaluate(images,gs,meta)
        count = len(rows)
        limit = budget(count,"10")
        bad = [r for r in rows if r["wrong"]]
        batch.update(sheets=" ".join(map(str,ids)),similarity=round(float(np.mean(per_pair(matrix,sheets))),8),
                     duplicates=collisions(images,gs) if name=="forms" else "",
                     review=limit,bad=len(bad),base_cross=sum(r["base_cross"] for r in bad))
        for method in METHODS:
            chosen = [r for r in rows if r[method+"_rank"]<=limit]
            batch[method+"_mixed"] = sum(r["cross"]>0 for r in chosen)
            batch[method+"_bad"] = sum(r["wrong"]>0 for r in chosen)
        for r in bad:
            issues.append(dict(**meta,index=r["index"],size=r["size"],wrong=r["wrong"],
                               cross=r["cross"],base_cross=r["base_cross"],review=limit,
                               **{m:r[m+"_rank"] for m in METHODS},signature=encode(r["signature"],ids)))
        batches.append(batch)
    for key in ("available","pages","pieces","gaps"):
        if len({sum(r[key] for r in batches if r["arm"]==arm) for arm in plans})!=1:
            raise ValueError("Mismatched arms")
    return batches,issues


def run(archive,dest,name):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    jobs = [(archive,name,r) for r in range(100,100+(3 if name=="forms" else BLOCKS[name][-1]))]
    batches,issues = [],[]
    with ProcessPoolExecutor(min(4,len(jobs))) as pool:
        for i,(b,e) in enumerate(pool.map(trial,jobs),1):
            batches.extend(b)
            issues.extend(e)
            print(name,i,flush=True)
    save(dest/(name+"_pools.csv"),batches)
    (dest/(name+"_errors.json")).write_text(json.dumps(issues,indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
