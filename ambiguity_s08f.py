"""Diagnose duplicate images vs duplicate seam profiles, after reconstruction."""
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import hashlib
from PIL import Image
from forms_s08f import forms,groups
from pools_s08f import inputs
from run_s08e import previous,reference,measure,visible,contacts
from run_s08f import save
from report_s08f import read
from assemble_s07 import mirror
from duplex_s08 import picture

CLASSES = ("tile","line","neither")


def repeated(items,owner):
    data = defaultdict(list)
    for i,key in items:
        data[key].append(i)
    return {i for ids in data.values() if len({owner[j//2] for j in ids})>1 for i in ids}


def signatures(x,owner):
    def tile(t):
        return tuple(sorted(hashlib.sha256(x[i].tobytes()).digest() for i in (t,t^1)))
    duplicate = repeated(((i,tile(i)) for i in range(0,len(x),2)),owner)
    def edge(t,axis,out):
        a,b = x[t],x[t^1]
        k = -1 if out else 0
        if axis:
            return (a[k].tobytes(),b[k].tobytes())
        return (a[:,k].tobytes(),b[:,-1-k].tobytes())
    lines = {(a,out):repeated(((t,edge(t,a,out)) for t in range(len(x))),owner)
             for a in range(2) for out in (True,False)}
    def classify(e):
        axis,i,j = e
        if (i & ~1) in duplicate or (j & ~1) in duplicate:
            return "tile"
        if i in lines[axis,True] or j in lines[axis,False]:
            return "line"
        return "neither"
    return classify,len(duplicate)


def lookup(gs,ids):
    return {int(t)//2:(int(ids[k]),r,c) for k,g in enumerate(gs)
            for r,row in enumerate(g) for c,t in enumerate(row) if t>=0}


def trial(job):
    rep,raw,images = job
    x,keys = forms()
    rows,examples = [],[]
    data = defaultdict(dict)
    for arm,k,ids,idx,gs in inputs(keys,401,rep,groups(rep)):
        pool = x[idx]
        parts,_,_ = previous(pool)
        stats = measure(parts,gs)
        ref = next(r for r in raw if r["rep"]==str(rep) and r["pool"]==str(k+1) and r["arm"]==arm)
        if any(int(ref[j])!=v for j,v in stats.items()):
            raise ValueError("Changed reconstruction")
        owner,truth,_ = reference(gs)
        classify,n = signatures(pool,owner)
        if n!=int(ref["duplicates"]):
            raise ValueError("Different duplicate count")
        loc = lookup(gs,ids+1)
        actual = contacts(parts)
        count = Counter()
        for e in actual | truth:
            a,i,j = e
            kind = classify(e)
            if e in truth:
                key = tuple(sorted([loc[i//2],loc[j//2]]))
                data[arm][key] = kind,e in actual
                count[kind,"available"] += 1
                count[kind,"correct"] += int(e in actual)
            else:
                count[kind,"cross" if owner[i//2]!=owner[j//2] else "within"] += 1
        for kind in CLASSES:
            rows.append(dict(rep=rep,arm=arm,pool=k+1,kind=kind,
                             **{m:count[kind,m] for m in ("available","correct","within","cross")}))
        for index,p in enumerate(parts):
            if len({owner[t//2] for r,c,t in p})<2:
                continue
            tag = f"form_{arm}_{rep}_{k+1}_{index}"
            for side,q in enumerate([p,mirror(p)]):
                Image.fromarray(picture(pool,q)).save(images/f"{tag}_{side}.png")
            examples.append(dict(tag=tag,tiles=[(r,c,int(t),*loc[t//2]) for r,c,t in p],
                                 edges=[dict(edge=e,kind=classify(e),correct=e in truth)
                                        for e in sorted(visible(p))]))
    if data["same"].keys()!=data["mixed"].keys():
        raise ValueError("Unpaired contacts")
    counts = Counter()
    for key,(a,ok) in data["mixed"].items():
        b,other = data["same"][key]
        counts[a,b,"available"] += 1
        counts[a,b,"mixed"] += int(ok)
        counts[a,b,"same"] += int(other)
        counts[a,b,"both"] += int(ok and other)
    paired = [dict(rep=rep,mixed_kind=a,same_kind=b,
                   **{k:counts[a,b,k] for k in ("available","mixed","same","both")})
              for a in CLASSES for b in CLASSES]
    return rows,examples,paired


def run(raw,dest,images):
    source = read(Path(raw)/"forms_pools.csv")
    dest,images = Path(dest),Path(images)
    images.mkdir(exist_ok=True,parents=True)
    dest.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(3) as pool:
        out = list(pool.map(trial,[(r,source,images) for r in range(100,103)]))
    save(dest/"ambiguity.csv",[r for rows,_,_ in out for r in rows])
    save(dest/"common.csv",[r for _,_,rows in out for r in rows])
    (dest/"examples.json").write_text(json.dumps([e for _,ex,_ in out for e in ex],indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
