"""Enumerate distractor sheets around the first S08e test collision."""
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from run_s08e import ROOT,digest,sample,N,mix,partition,evaluate
from run_s08f import encode,save
from report_s08f import read
from report_s08e import budget
from pools_s08f import similarities,per_pair

SOURCE = None


def prepare(archive):
    pages,keys = [],[]
    for i in range(1,21,4):
        _,x,gs = sample(archive,"D2",i,0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    x = np.concatenate(pages)
    order,gs = mix(keys,1,21)
    return x[order],gs,similarities(x,keys)


def pools():
    return [sorted((1,4,*c)) for c in combinations([2,3,5,6,7,8,9,10],3)]


def trial(job):
    global SOURCE
    archive,sheets = job
    if SOURCE is None or SOURCE[0]!=archive:
        SOURCE = archive,prepare(archive)
    x,keys,matrix = SOURCE[1]
    ids = [i-1 for i in sheets]
    gs = [keys[i] for i in ids+[j for j in range(10) if j not in ids]]
    _,idx,sub = next(partition(gs,5))
    b,rows = evaluate(x[idx],sub,dict(stage="replay"))
    mixed = [r for r in rows if r["cross"]]
    k = budget(len(rows),"10")
    return dict(sheets=" ".join(map(str,sheets)),similarity=round(float(np.mean(per_pair(matrix,ids))),8),
                **b,review=k,chosen=sum(r["vote_rank"]<=k for r in mixed),
                ranks=" ".join(str(r["vote_rank"]) for r in mixed),
                signature="|".join(encode(r["signature"],sheets) for r in mixed))


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    with ProcessPoolExecutor(5) as executor:
        rows = list(executor.map(trial,[(archive,s) for s in pools()]))
    def select(file):
        return next(r for r in read(ROOT/"S08e"/file) if r["data"]=="D2" and r["rep"]=="21"
                    and r["pool"]=="5" and r["first"]=="1" and int(r["cross"])>0)
    old = select("main_batches.csv")
    event = select("events.csv")
    first = rows[0]
    if (first["sheets"]!="1 2 3 4 5" or first["signature"]!=encode(event["signature"],[1,2,3,4,5])
        or first["ranks"]!=event["vote_rank"]
        or any(str(v)!=old[k] for k,v in first.items() if k in old and k!="stage")):
        raise ValueError("Did not reproduce S08e")
    save(Path(dest)/"replay.csv",rows)


if __name__=="__main__":
    run(*sys.argv[1:])
