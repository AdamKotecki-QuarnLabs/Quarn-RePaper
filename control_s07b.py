"""Additional sensitivity analysis. Same twenty scans, different pairings."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import csv
import json
from pathlib import Path
import sys
import numpy as np
from run_s07b import examples,stats,truth,solution
from run_s07 import shuffle,SEED
from assemble_s07 import edge_matrices
from rollback_s07b import canonical,proposals,rollback,pack


def square_votes(edges):
    nxt = [{},{}]
    for axis,i,j in edges:
        nxt[axis][i] = j
        if axis==0:
            nxt[axis][j^1] = i^1
        else:
            nxt[axis][i^1] = j^1
    right,down = nxt
    support = set()
    for i,b in right.items():
        c = down.get(i)
        d = down.get(b)
        if c is not None and d is not None and right.get(c)==d and len({t//2 for t in (i,b,c,d)})==4:
            support.update([canonical(0,i,b),canonical(1,i,c),canonical(1,b,d),canonical(0,c,d)])
    return support


def decisions(x):
    costs = edge_matrices(x)
    edges = proposals(costs)
    keep,_,parts = rollback(edges,len(x)//2)
    g,status = pack(x,costs,parts)
    support = square_votes(edges)
    alt,_,groups = rollback(sorted(edges,key=lambda e:e not in support),len(x)//2)
    first = (keep,g,status)
    if len(alt)<=len(keep):
        return first,first
    return first,(alt,*pack(x,costs,groups))


def outcome(selection,key):
    links,g,status = selection
    a = stats(links,truth(key),key.size)
    b = solution(g,status,key)
    if b["status"]=="perfect" and not any(np.array_equal(g,k) for k in (key,key[:,::-1]^1)):
        raise ValueError("Placement error")
    return dict(correct=a["correct"],errors=a["errors"],largest=a["largest"],clean4=a["clean4"],**b)


def block(task):
    archive,shift = task
    out = []
    for name,x,key in examples(archive,shift):
        first,other = decisions(x)
        row = dict(pair=name,shift=shift,changed=int(first is not other))
        for method,value in (("primary",first),("extra",other)):
            row.update({method+"_"+k:v for k,v in outcome(value,key).items()})
        if shift==0:
            z,inv = shuffle(x[::-1],SEED+int(name[:2])+500)
            repeat = outcome(decisions(z)[0],inv[len(x)-1-key])
            row["repeat_same_metrics"] = int(repeat==outcome(first,key))
            row["repeat_status"] = repeat["status"]
        out.append(row)
    print("Shift",shift,flush=True)
    return out


def summary(rows):
    a = dict(n=len(rows),changed=sum(r["changed"] for r in rows))
    for method in ("primary","extra"):
        a[method] = {k:sum(r[method+"_"+k] for r in rows) for k in ("correct","errors","clean4")}
        a[method]["median_largest"] = float(np.median([r[method+"_largest"] for r in rows]))
        a[method]["layout"] = dict(Counter(r[method+"_status"] for r in rows))
    return a


def run(archive,dest):
    with ProcessPoolExecutor(4) as pool:
        blocks = list(pool.map(block,[(archive,s) for s in range(10)]))
    rows = sum(blocks,[])
    if len(set(r["pair"] for r in rows))!=100:
        raise ValueError("Pair grid incomplete")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/"pairings.csv").open("w") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    result = dict(original=summary(rows[:10]),alternative_pairs=summary(rows[10:]),
                  same_metrics=sum(r["repeat_same_metrics"] for r in rows[:10]),
                  reshuffled=dict(Counter(r["repeat_status"] for r in rows[:10])))
    (dest/"control.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
