"""Aggregate paired results without conflating repeated scans with distinct pages."""
import csv
import json
from pathlib import Path
import sys
from decide_s08c import reasons
from run_s08c import save,STAGES

METHODS = ("s08","w1","guard","anchor","group")


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def attrs(r):
    return {k:float(r[k]) for k in ("anchor","jump","mean","support","added")}


def report(source,dest):
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    total,fail,per_rep = {},[],[]
    for stage,reps in STAGES.items():
        rows = load(Path(source)/(stage+".csv"))
        entries = load(Path(source)/(stage+"_groups.csv"))
        for data,n in [("D3",25),("D2",5)]:
            methods = {}
            block = [r for r in rows if r["data"]==data]
            for tag in METHODS:
                selected = [r for r in block if r["method"]==tag]
                if len(selected)!=n*len(reps) or len({(r["rep"],r["batch"]) for r in selected})!=len(selected):
                    raise ValueError("Incomplete table")
                def counts(items):
                    return {k:sum(int(r[k]) for r in items) for k in selected[0]
                            if k not in ("data","batch","rep","method")}
                methods[tag] = counts(selected)
                for rep in reps:
                    part = [r for r in selected if int(r["rep"])==rep]
                    if len(part)!=n:
                        raise ValueError("Incomplete replicate")
                    per_rep.append(dict(stage=stage,data=data,rep=rep,method=tag,**counts(part)))
            base,w,g = [methods[k] for k in ("s08","w1","group")]
            a = [r for r in entries if r["data"]==data]
            keeps = [r for r in a if not reasons(attrs(r))]
            for m,sub in [(w,a),(g,keeps)]:
                if (sum(int(r["added"])-int(r["wrong"]) for r in sub)!=m["new_ok"] or
                    sum(int(r["wrong"]) for r in sub)!=m["new_wrong"]):
                    raise ValueError("Inconsistent contact counts")
            for r in a:
                if int(r["wrong"]):
                    fail.append(dict(stage=stage,**r,decision=",".join(reasons(attrs(r))) or "keep"))
            majority = 2*g["new_ok"]>w["new_ok"]
            no_cross = g["cross"]<=base["cross"]
            reduction = 2*g["new_wrong"]<=w["new_wrong"] if w["new_wrong"] else None
            total[stage+"/"+data] = dict(methods=methods,extensions=len(a),accepted=len(keeps),
                saved_fraction=round(g["new_ok"]/w["new_ok"],6) if w["new_ok"] else None,
                errors_caught=w["new_wrong"]-g["new_wrong"],majority=majority,
                no_new_cross=no_cross,half_errors_removed=reduction,
                passed=majority and no_cross and reduction)
            save(dest/(stage+"_"+data+".csv"),block)
    save(dest/"per_rep.csv",per_rep)
    save(dest/"failed_extensions.csv",fail)
    (dest/"results.json").write_text(json.dumps(total,indent=2)+"\n")


if __name__=="__main__":
    report(*sys.argv[1:])
