"""Reconcile counts and repeated sites from the S08g experiment."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from report_s08f import read,pair,save

METHODS=("base","border","table","both")
FIELDS=("pieces","available","correct","cross","within","mixed","mixed_tiles","clean4",
        "flagged","removed","lost_correct")
EXPECTED={("control","D2"):6,("control","D3"):1,("control","forms"):5,
          ("test","D2"):64,("test","D3"):50,("test","forms"):50,("test","forms_new"):50}


def grouped(rows,keys):
    result=defaultdict(list)
    for r in rows:
        result[tuple(r[k] for k in keys)].append(r)
    return result


def signatures(r):
    return r["signature"].split("|") if r["signature"] else []


def check(rows):
    by=grouped(rows,("phase","data","rep","first","start"))
    for batch in by.values():
        versions={r["method"]:r for r in batch}
        if len(batch)!=4 or set(versions)!=set(METHODS):
            raise ValueError("Missing or repeated variant")
        base=versions["base"]
        for r in batch:
            if any(base[k]!=r[k] for k in ("pieces","available","sheets","gaps")):
                raise ValueError("Different input")
            if int(base["correct"])-int(r["correct"])!=int(r["lost_correct"]):
                raise ValueError("Contact accounting")
            if sum(int(base[k])-int(r[k]) for k in ("correct","within","cross"))!=int(r["removed"]):
                raise ValueError("Unexpected change")
            if len(signatures(r))!=int(r["cross"]) or set(signatures(r))-set(signatures(base)):
                raise ValueError("Site mismatch")
            if int(r["removed"])>int(r["flagged"]):
                raise ValueError("Unflagged removal")
        for arm in ("table","border"):
            if set(signatures(versions["both"]))-set(signatures(versions[arm])):
                raise ValueError("Non-monotone split")


def summary(rows):
    check(rows)
    totals,sites=[],[]
    for (phase,data),block in grouped(rows,("phase","data")).items():
        variants=grouped(block,("method",))
        seen={}
        for m in METHODS:
            v=variants[m,]
            seen[m]=Counter(e for r in v for e in signatures(r))
            sums={k:sum(int(r[k]) for r in v) for k in FIELDS}
            if m=="base":
                original=sums
            def kept(key):
                return round(100*sums[key]/original[key],5) if original[key] else ""
            totals.append(dict(phase=phase,data=data,method=m,pools=len(v),**sums,
                               sites=len(seen[m]),pairs=len({pair(e) for e in seen[m]}),
                               kept_pct=kept("correct"),clean4_pct=kept("clean4")))
        for site in sorted(seen["base"]):
            sites.append(dict(phase=phase,data=data,site=site,**{m:seen[m][site] for m in METHODS}))
    return totals,sites


def run(folder):
    folder=Path(folder)
    totals,sites=summary(read(folder/"pools.csv"))
    if {(r["phase"],r["data"]):r["pools"] for r in totals}!=EXPECTED:
        raise ValueError("Incomplete run")
    rims=[]
    for (name,),v in grouped(read(folder/"boundary.csv"),("data",)).items():
        counts={k:sum(int(r[k]) for r in v) for k in ("edges","outer","detected","missed","false_positive")}
        if counts["outer"]!=counts["detected"]+counts["missed"] or len(v)!={"D2":10,"D3":50,"forms":25,"forms_new":25}[name]:
            raise ValueError("Incomplete perimeter audit")
        rims.append(dict(data=name,sheets=len(v),**counts))
    for stem,items in [("summary",totals),("sites",sites),("boundary_summary",rims)]:
        save(folder/(stem+".csv"),items)


if __name__=="__main__":
    run(sys.argv[1])
