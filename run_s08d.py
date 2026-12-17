"""Reproduce the paired S08c trials and repeat on fixed new masks."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import sys
import numpy as np
from run_s08b import N, ROOT, digest, sample, measure, reference
from pool_s08c import mix, partition
from run_s08c import save
from group_s08c import contacts
from faces_s08d import previous, refine, MODES


def trial(job, modes=MODES):
    archive, data, first, rep = job
    pages, keys = [], []
    for i in range(first, first+20, 4):
        _, x, gs = sample(archive, data, i, 0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    order, grids = mix(keys, first, rep)
    images = np.concatenate(pages)[order]
    rows, errors, signals = [], [], defaultdict(Counter)
    stage = "known" if rep <= 3 else "repeat"
    for size in (2, 5):
        for start, idx, gs in partition(grids, size):
            x = images[idx]
            picked, old, _ = previous(x)
            variants, votes = refine(x, old, picked, modes)
            owner, truth, _ = reference(gs)
            base, now = contacts(old), contacts(picked)
            meta = dict(data=data, rep=rep, pool=size, first=first+2*start)
            kept = {name: contacts(out) for name,out in variants.items()}
            for e, v in votes.items():
                a, i, j = e
                flags = [u[0] for u in v]
                category = ("blank" if 0 in flags else "both" if sum(flags)==2
                            else "one" if 1 in flags else "neither")
                record = signals[stage,data,size,category]
                if e in truth:
                    record["correct"] += 1
                    for name in modes:
                        record[name] += int(e in kept[name])
                else:
                    cross = owner[i//2] != owner[j//2]
                    record["cross" if cross else "within"] += 1
                    errors.append(dict(**meta,axis=a,i=i,j=j,cross=int(cross),vote1=v[0][0],
                                       dice1=v[0][1],vote2=v[1][0],dice2=v[1][1],
                                       **{m:int(e in kept[m]) for m in modes}))
            for name,out in dict(s08=old,group=picked,**variants).items():
                edges = contacts(out)
                rows.append(dict(**meta, method=name, **measure(out,gs),
                                 new_ok=len((edges-base)&truth),new_wrong=len(edges-base-truth),
                                 lost=len((now-edges)&truth)))
    return rows,errors,signals


def run(archive, dest):
    if digest(archive) != json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    jobs = [(archive,a,i,r) for r in range(1,9)
            for a,n in (("D2",20),("D3",100)) for i in range(1,n+1,20)]
    rows, errors, signals = [], [], defaultdict(Counter)
    with ProcessPoolExecutor(4) as pool:
        for i,(batch,failed,counts) in enumerate(pool.map(trial,jobs),1):
            rows.extend(batch)
            errors.extend(failed)
            for key, counts_here in counts.items():
                signals[key].update(counts_here)
            print(i, "of", len(jobs), flush=True)
    by = ("data","rep","pool","first","method")
    key = lambda r: tuple(str(r[k]) for k in by)
    with (ROOT/"S08c/pool.csv").open() as f:
        ref = {key(r):r for r in csv.DictReader(f) if r["method"] in ("s08","group")}
    total = defaultdict(Counter)
    for r in rows:
        if r["rep"] <= 3 and r["method"] in ("s08","group"):
            original = ref.pop(key(r))
            if any(str(v)!=original[k] for k,v in r.items() if k!="lost"):
                raise ValueError("Baseline mismatch "+str(key(r)))
        stage = "known" if r["rep"] <= 3 else "repeat"
        total[stage,r["data"],r["pool"],r["method"]].update({k:v for k,v in r.items() if k not in by})
    if ref:
        raise ValueError("Missing comparisons")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/"trials.csv",rows)
    save(dest/"errors.csv",errors)
    save(dest/"signals.csv",[dict(stage=s,data=d,pool=p,vote=c,
                                  **{k:r[k] for k in ("correct","within","cross",*MODES)})
                              for (s,d,p,c),r in sorted(signals.items())])
    save(dest/"summary.csv",[dict(stage=s,data=d,pool=p,method=m,**r)
                              for (s,d,p,m),r in sorted(total.items())])


if __name__ == "__main__":
    run(*sys.argv[1:])
