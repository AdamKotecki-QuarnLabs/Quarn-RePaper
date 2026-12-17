"""Count contacts, distinct cross-sheet sites, pairs and matched changes."""
from collections import Counter
import csv
from itertools import combinations
import json
from pathlib import Path
import sys
import numpy as np
from run_s08f import BLOCKS, METHODS, save

COUNTS = ("available","correct","cross","within","mixed","base_cross","bad","exported",
          "review","pieces","groups","clean4","gaps","refused","mixed_tiles","complete")


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def pair(edge):
    left,right = edge.split(":")[1].split("-")
    return tuple(sorted(int(t.split(".")[0]) for t in (left,right)))


def counts(rows,issues):
    counts = {k:sum(int(r[k]) for r in rows) for k in COUNTS}
    sites = Counter(e for r in issues for e in r["signature"].split("|") if e)
    pairs = {pair(e) for e in sites}
    if (len(issues)!=counts["bad"] or sum(sites.values())!=counts["cross"]
            or sum(r["cross"]>0 for r in issues)!=counts["mixed"]
            or sum(r["wrong"] for r in issues)!=counts["within"]+counts["cross"]):
        raise ValueError("Mismatch in recorded groups")
    def expected(field):
        return round(sum(int(r[field])*int(r["review"])/max(1,int(r["exported"])) for r in rows),4)
    seen = Counter(p for r in rows for p in combinations(sorted(map(int,r["sheets"].split())),2))
    if not pairs<=set(seen):
        raise ValueError("Unexposed pair")
    meta = dict(pools=len(rows),similarity=round(float(np.mean([float(r["similarity"]) for r in rows])),6),
                coverage=round(100*counts["correct"]/counts["available"],4),
                mixed_pools=sum(int(r["mixed"])>0 for r in rows),distinct_edges=len(sites),
                distinct_pairs=len(pairs),pairs_exposed=len(seen),
                duplicates=sum(int(r["duplicates"] or 0) for r in rows) if rows[0]["duplicates"] else "")
    for m in METHODS:
        for field in ("mixed","bad"):
            k = m+"_"+field
            meta[k] = sum(int(r[k]) for r in rows)
    meta.update(random_mixed=expected("mixed"),random_bad=expected("bad"))
    return dict(**meta,**counts),sites,seen


def run(raw,dest):
    raw,dest = Path(raw),Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    stats,changes,events,sites,exposures,batches = [],[],[],[],[],[]
    for name in (*BLOCKS,"forms"):
        rows = read(raw/(name+"_pools.csv"))
        errors = json.loads((raw/(name+"_errors.json")).read_text())
        forms = name=="forms"
        arms = ("mixed","same") if forms else ("random","similar")
        n,reps = (25,3) if forms else (BLOCKS[name][2]//2,BLOCKS[name][3])
        if len(rows)!=reps*n//5*2:
            raise ValueError("Incomplete block")
        batches.extend(rows)
        events.extend(errors)
        arms_data = []
        for arm in arms:
            batch = [r for r in rows if r["arm"]==arm]
            err = [r for r in errors if r["arm"]==arm]
            fields,edges,pairs = counts(batch,err)
            stats.append(dict(block=name,arm=arm,**fields))
            for e in sorted(edges):
                a,b = pair(e)
                sites.append(dict(block=name,arm=arm,a=a,b=b,edge=e,occurrences=edges[e],exposed=pairs[a,b]))
            for a,b in sorted(pairs):
                exposures.append(dict(block=name,arm=arm,a=a,b=b,together=pairs[a,b],
                                      cross=sum(k for e,k in edges.items() if pair(e)==(a,b))))
            by_rep = {}
            for rep in range(100,100+reps):
                selected = [r for r in batch if int(r["rep"])==rep]
                ids = [int(i) for r in selected for i in r["sheets"].split()]
                if len(ids)!=n or len(set(ids))!=n:
                    raise ValueError("Missing or repeated sheet")
                totals = counts(selected,[r for r in err if r["rep"]==rep])[0]
                by_rep[rep] = (sorted(ids),totals)
            arms_data.append(by_rep)
        for rep in arms_data[0]:
            (a,base),(b,hard) = [d[rep] for d in arms_data]
            if a!=b or base["available"]!=hard["available"] or base["pieces"]!=hard["pieces"]:
                raise ValueError("Unmatched input")
            changes.append(dict(block=name,rep=rep,**{k:round(hard[k]-base[k],6)
                             for k in ("similarity","correct","coverage","within","cross","bad","mixed")}))
    for stem,items in [("pools",batches),("summary",stats),("paired",changes),
                       ("exposures",exposures),("events",events),("sites",sites)]:
        if items:
            save(dest/(stem+".csv"),items)
        else:
            raise ValueError("No data for "+stem)


if __name__=="__main__":
    run(*sys.argv[1:])
