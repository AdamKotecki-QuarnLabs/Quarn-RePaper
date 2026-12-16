"""Additional physical-strip test, single combined pool and margin ablation."""
from pathlib import Path
import csv
import json
import sys
import zipfile
import numpy as np
from strips_s08 import digest,ROOT,samples,SEED,included,matrix,measure,chains,mutual


def margin(s):
    out = np.partition(s,-2,axis=1)[:,-2]
    inc = np.partition(s,-2,axis=0)[-2]
    return s-np.maximum(out[:,None],inc[None,:])


def test(group,batches):
    names,rows,labels = [],[],[]
    for batch,pages in batches:
        for name,x in zip(batch,pages):
            names.append(name)
            for i in included(len(x),int(name[1:]),10):
                labels.append((name,int(i),len(x)))
                rows.append(x[i])
    order = np.random.default_rng([SEED,8,90]).permutation(len(rows))
    table = [labels[i] for i in order]
    grids = {}
    for i,(name,loc,n) in enumerate(table):
        if name not in grids:
            grids[name] = np.full((1,n),-1)
        grids[name][0,loc] = 2*i
    s = matrix(np.stack(rows)[order])
    m = margin(s)
    diag,stats = [],{}
    for method,cut in (("mutual",-np.inf),("gate",0.5),("margin",-np.inf)):
        scores = s if method!="margin" else np.where(m>0.10,s,-np.inf)
        parts = chains(scores,cut)
        stats[method] = measure(parts,list(grids.values()))
        if method!="gate":
            continue
        for part in parts:
            for a,b in zip(part,part[1:]):
                i,j = a[2]//2,b[2]//2
                doc,x,n = table[i]
                other,y,k = table[j]
                if doc==other and y==x+1:
                    continue
                diag.append(dict(data=group,pool=len(names),source=doc,idx=x+1,n=n,
                                 target=other,jdx=y+1,k=k,score=round(float(s[i,j]),6),
                                 advantage=round(float(m[i,j]),6)))
    return stats,diag


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    totals,diag = {},[]
    with zipfile.ZipFile(archive) as z:
        for group in ("D2","D3"):
            batches = list(samples(z,group))
            for pool,data in [("ten",[b]) for b in batches]+[("all",batches)]:
                stats,fail = test(group,data)
                diag.extend(fail)
                for method,counts in stats.items():
                    acc = totals.setdefault("/".join((group,pool,method)),{})
                    for k,v in counts.items():
                        acc[k] = acc.get(k,0)+int(v)
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"stress.json").write_text(json.dumps(totals,indent=2,sort_keys=True)+"\n")
    with (dest/"gate_errors.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=diag[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(diag)


if __name__=="__main__":
    run(*sys.argv[1:])
