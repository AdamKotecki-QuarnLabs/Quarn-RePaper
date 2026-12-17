"""Exploratory one-vote control with fresh damage draws."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter, defaultdict
from pathlib import Path
import sys
import json
from run_s08d import trial, save, digest, ROOT


def worker(job):
    return trial(job, ("both","either"))


def run(archive,dest):
    if digest(archive) != json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    jobs = [(archive,"D2",1,1)] + [(archive,"D2",1,r) for r in range(9,14)]
    jobs += [(archive,"D3",i,r) for r in (9,10) for i in range(1,101,20)]
    rows, errors, totals = [], [], defaultdict(Counter)
    with ProcessPoolExecutor(4) as pool:
        for i,(batch,failed,_) in enumerate(pool.map(worker,jobs),1):
            rows.extend(batch)
            errors.extend(failed)
            for item in batch:
                stage = "known" if item["rep"] == 1 else "extra"
                key = stage,item["data"],item["pool"],item["method"]
                totals[key].update({k:v for k,v in item.items()
                                    if k not in ("data","rep","first","method","pool")})
            print(i, "of", len(jobs), flush=True)
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/"extra.csv",rows)
    save(dest/"extra_errors.csv",errors)
    save(dest/"extra_summary.csv",[dict(stage=s,data=d,pool=p,method=m,**r)
                                    for (s,d,p,m),r in sorted(totals.items())])


if __name__=="__main__":
    run(*sys.argv[1:])
