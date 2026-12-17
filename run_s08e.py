"""Freeze queues before reading ground truth. Generate paired measurements."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from run_s08d import N, ROOT, digest, sample, mix, partition, reference, previous, measure
from review_s08e import describe, ranked, METHODS
from group_s08c import contacts
from measure_s08 import visible


def fingerprint(grids, edges, owner):
    # Stable within the source block across permutations, faces, masks and pool sizes.
    loc = {int(t)//2:(doc,r,c,int(t)%2) for doc,g in enumerate(grids)
           for (r,c),t in np.ndenumerate(g) if t>=0}
    out = []
    for axis,i,j in edges:
        if owner[i//2]==owner[j//2]:
            continue
        def pos(t):
            d,r,c,f = loc[t//2]
            return f"{d}.{r}.{c}.{f^(t%2)}"
        a = (pos(i),pos(j))
        b = (pos(j^1),pos(i^1)) if axis==0 else (pos(i^1),pos(j^1))
        out.append(str(axis)+":"+"-".join(min(a,b)))
    return sorted(out)


def evaluate(x, grids, meta):
    parts,old,_ = previous(x)
    rows = describe(x,parts)
    for method in METHODS:
        for i,row in enumerate(ranked(rows,method),1):
            row[method+"_rank"] = i
    if meta["stage"] in ("contrast","control"):
        rows_by_id = {r["index"]:r for r in rows}
        soft = describe(x,parts,soft=True)
        for i,r in enumerate(ranked(soft),1):
            by_id = rows_by_id[r["index"]]
            by_id.update(contrast=r["combined"],contrast_rank=i,contrast_edge=r["witness"])
    owner, truth, _ = reference(grids)
    base = contacts(old)
    measured = measure(parts,grids)
    for row in rows:
        part = parts[row["index"]]
        edges = visible(part)
        errors = edges-truth
        foreign = {e for e in errors if owner[e[1]//2]!=owner[e[2]//2]}
        row.update(count=len(rows),wrong=len(errors),cross=len(foreign),
                   inherited=len(errors & base),base_cross=len(foreign & base),
                   signature="|".join(fingerprint(grids,foreign,owner)) if foreign else "",
                   witness_wrong=int(row["witness"] in errors),
                   witness_cross=int(row["witness"] in foreign))
        row.pop("tie")
    if (sum(r["cross"] for r in rows)!=measured["cross"] or
            sum(r["wrong"] for r in rows)!=measured["cross"]+measured["within"] or
            sum(r["cross"]>0 for r in rows)!=measured["mixed"]):
        raise ValueError("Unaccounted errors outside exported groups")
    return dict(**meta,**measured,exported=len(rows)),[dict(**meta,**r) for r in rows]


def trial(job):
    archive,stage,data,first,rep = job
    pages,keys = [],[]
    for i in range(first,first+20,4):
        _,x,gs = sample(archive,data,i,0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    order,grids = mix(keys,first,rep)
    images = np.concatenate(pages)[order]
    batches,results = [],[]
    for size in (2,5):
        for start,idx,gs in partition(grids,size):
            meta = dict(stage=stage,data=data,rep=rep,pool=size,first=first+2*start)
            batch,rows = evaluate(images[idx],gs,meta)
            batches.append(batch)
            results.extend(rows)
    return batches,results


def jobs(archive):
    for data,first,rep in (("D2",1,1),("D2",1,11),("D3",81,10)):
        yield archive,"known",data,first,rep
    for rep in range(20,44):
        yield archive,"test","D2",1,rep
        if rep<32:
            for first in range(1,101,20):
                yield archive,"test","D3",first,rep


def supplementary(archive):
    for rep in [1,11,*range(44,64)]:
        yield archive,"control" if rep<44 else "contrast","D2",1,rep


def run(archive,dest,stage="main"):
    if stage not in ("main","contrast"):
        raise ValueError(stage)
    work = jobs if stage=="main" else supplementary
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(5) as pool, (dest/"batches.csv").open("w") as a, (dest/"queues.csv").open("w") as b:
        for i,(batches,rows) in enumerate(pool.map(trial,work(archive)),1):
            if i==1:
                wa = csv.DictWriter(a,fieldnames=batches[0],lineterminator="\n")
                wb = csv.DictWriter(b,fieldnames=rows[0],lineterminator="\n")
                wa.writeheader()
                wb.writeheader()
            wa.writerows(batches)
            wb.writerows(rows)
            a.flush()
            b.flush()
            print(i,flush=True)


if __name__=="__main__":
    run(*sys.argv[1:])
