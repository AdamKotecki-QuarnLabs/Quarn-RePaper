"""Reconcile preceding scores and aggregate matched group budgets."""
from collections import defaultdict, Counter
import csv
import gzip
import math
from pathlib import Path
import sys
from review_s08e import METHODS
from run_s08c import save
from run_s08b import ROOT


def read(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f))


def budget(n,level):
    if level=="first":
        return min(n,1)
    if level not in ("10","20"):
        raise ValueError(level)
    return (n*int(level)+99)//100


def probabilities(rows,method,k):
    n = len(rows)
    if method=="random":
        return [k/n]*n
    if not 0<k<=n:
        raise ValueError("Invalid budget")
    values = [float(r[method]) for r in rows]
    cut = sorted(values)[k-1]
    weight = (k-sum(v<cut for v in values))/values.count(cut)
    return [float(v<cut)+weight*(v==cut) for v in values]


def group_key(r):
    return tuple(r[k] for k in ("data","rep","pool","first"))


def reconcile(old,batches):
    for batch in batches:
        if batch["stage"] not in ("known","control"):
            continue
        row = old[group_key(batch)]
        if any(batch[k]!=row[k] for k in row if k in batch):
            raise ValueError(("S08d mismatch",batch))


def summary(queues,methods):
    for level in ("first","10","20"):
        for method in (*methods,"random"):
            total = Counter()
            for rows in queues:
                n = len(rows)
                k = budget(n,level)
                if n==0:
                    continue
                total.update(groups=n,review=k,batches=1)
                weights = probabilities(rows,method,k)
                if not math.isclose(sum(weights),k):
                    raise ValueError("Inconsistent expected count")
                for row,p in zip(rows,weights):
                    chosen = p if method=="random" else int(int(row[method+"_rank"])<=k)
                    total["pieces"] += int(row["size"])
                    total["review_pieces"] += chosen*int(row["size"])
                    total["ties"] += int(method!="random" and 0<p<1)
                    for key,label in (("cross","mixed"),("wrong","bad"),("base_cross","base_mixed"),
                                      ("inherited","base_bad")):
                        is_error = int(int(row[key])>0)
                        total[label] += is_error
                        total[label+"_found"] += chosen*is_error
                        total[label+"_expected"] += p*is_error
            yield dict(level=level,method=method,**{k:round(v,5) for k,v in total.items()})


def run(main,contrast,remix,dest):
    old = {group_key(r):r for file in ("trials","extra")
           for r in read(ROOT/"S08d"/(file+".csv")) if r["method"]=="group"}
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    stats,events,checks = [],[],[]
    for folder,label,expected in [(main,"main",609),(contrast,"contrast",154),(remix,"remix",245)]:
        path = Path(folder)
        batches = read(path/"batches.csv")
        if len(batches)!=expected or len({group_key(r) for r in batches})!=expected:
            raise ValueError("Incomplete run")
        reconcile(old,batches)
        save(dest/(label+"_batches.csv"),batches)
        raw = (path/"queues.csv").read_bytes()
        (dest/(label+"_queues.csv.gz")).write_bytes(gzip.compress(raw,mtime=0))
        data = defaultdict(list)
        for r in read(path/"queues.csv"):
            data[group_key(r)].append(r)
        methods = METHODS if label!="contrast" else (*METHODS,"contrast")
        by = defaultdict(list)
        for batch in batches:
            rows = data.pop(group_key(batch),[])
            if len(rows)!=int(batch["exported"]) or any(int(r["count"])!=len(rows) for r in rows):
                raise ValueError("Missing groups")
            for m in methods:
                if sorted(int(r[m+"_rank"]) for r in rows)!=list(range(1,len(rows)+1)):
                    raise ValueError("Invalid ranking")
            if sum(int(r["cross"])>0 for r in rows)!=int(batch["mixed"]):
                raise ValueError("Wrong number of mixed groups")
            by[batch["stage"],batch["data"],batch["pool"]].append(rows)
            for r in rows:
                if int(r["wrong"]):
                    events.append({k:r.get(k,"") for k in
                                   ("stage","data","rep","pool","first","index","size","count",
                                    "wrong","cross","base_cross","inherited","signature","witness_wrong",
                                    "witness_cross",*[m+"_rank" for m in (*METHODS,"contrast")])})
        if data:
            raise ValueError("Unknown group")
        for (stage,corpus,pool),queues in sorted(by.items()):
            meta = dict(stage=stage,data=corpus,pool=pool)
            all_rows = [r for q in queues for r in q]
            mixed = [r for r in all_rows if int(r["cross"])]
            signatures = {(r["first"] if stage!="remix" else "",r["signature"]) for r in mixed}
            checks.append(dict(**meta,inputs=len(queues),groups=len(all_rows),mixed=len(mixed),
                               distinct=len(signatures),pointed=sum(int(r["witness_cross"]) for r in mixed),
                               bad=sum(int(r["wrong"])>0 for r in all_rows),
                               pointed_bad=sum(int(r["witness_wrong"]) for r in all_rows),
                               zero=sum(float(r["combined"])==0 for r in all_rows),
                               soft_zero=sum(float(r["contrast"])==0 for r in all_rows)
                               if "contrast" in methods else ""))
            stats.extend(dict(**meta,**r) for r in summary(queues,methods))
    save(dest/"summary.csv",stats)
    save(dest/"checks.csv",checks)
    save(dest/"events.csv",events)


if __name__=="__main__":
    run(*sys.argv[1:])
