"""Paired page-level comparisons. No coordinates enter the solver."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scores_s05 import shuffle_ids, ROOT
from solve_s05 import solve, candidate_mask


def truth(ids):
    n = len(ids)
    c, r = np.divmod(ids,4)
    t = r + np.arange(2)[:,None] - (c%2==0)
    valid = (c<n//4-1) & (t>=0) & (t<4)
    dst = ((c+1)*4+t)[valid]
    y = np.full((2,n),-1)
    y[valid] = np.argsort(ids)[dst]
    return y, (c<n//4-1) & (r==2)


def stats(pred, ref, y, central):
    ok = (pred==y) & (y>=0)
    hit = ok[:,central]
    old = (ref==y)[:,central]
    empty = pred[:,central]<0
    return dict(contacts=hit.size, hits=hit.sum(), both=hit.all(0).sum(),
                false=(~hit & ~empty).sum(), skipped=empty.sum(),
                fixed=(hit & ~old).sum(), spoiled=(old & ~hit & ~empty).sum(),
                dropped=(old & empty).sum(), valid=(y>=0).sum(),
                all_hits=ok.sum(), all_false=((pred>=0)&~ok).sum(),
                border_false=((pred>=0)&(y<0)).sum(),
                all_skipped=((pred<0)&(y>=0)).sum(),
                perfect=int(np.array_equal(pred,y)))


def page_rows(s, group, page, prior):
    local = s.argmax(-1)
    trials = {"local":local}
    for k in (5,30):
        for name,p in solve(s,k).items():
            trials[name+str(k)] = p
            d,i = np.where(p>=0)
            if not candidate_mask(s,k)[d,i,p[d,i]].all():
                raise ValueError("Unlisted edge")
    ids = shuffle_ids(group,page,s.shape[-1])
    y,m = truth(ids)
    top = {k:int(np.take_along_axis(candidate_mask(s,k)[:,m],y[:,m,None],axis=2).sum())
           for k in (5,30)}
    base = stats(local,local,y,m)
    expected = [int(prior[f]) for f in ("contacts","full","full_both","full_top5")]
    if [base["contacts"],base["hits"],base["both"],top[5]] != expected:
        raise ValueError(f"S04 mismatch {group}/{page} {base} {expected} {top}")
    for method,p in trials.items():
        rec = stats(p,local,y,m)
        yield dict(group=group,page=page,method=method,top5=top[5],top30=top[30],
                   **{k:int(v) for k,v in rec.items()})


def summary(rows):
    methods = list(dict.fromkeys(r["method"] for r in rows))
    baseline = [r for r in rows if r["method"]=="local"]
    boot = np.random.default_rng(20261216).integers(len(baseline),size=(5000,len(baseline)))
    denom = np.array([r["contacts"] for r in baseline])[boot].sum(1)
    out = {}
    for method in methods:
        part = [r for r in rows if r["method"]==method]
        delta = np.array([r["hits"]-b["hits"] for r,b in zip(part,baseline,strict=True)])
        x = {k:sum(r[k] for r in part) for k in baseline[0] if k not in ("group","page","method")}
        ci = np.quantile(100*delta[boot].sum(1)/denom,[.025,.975])
        x.update(hit_pct=round(100*x["hits"]/x["contacts"],4),
                 gain_pp=round(100*int(delta.sum())/x["contacts"],4),
                 gain_ci95=ci.round(4).tolist(), wins=int((delta>0).sum()),losses=int((delta<0).sum()),
                 all_precision_pct=round(100*x["all_hits"]/max(1,x["all_hits"]+x["all_false"]),4),
                 all_recall_pct=round(100*x["all_hits"]/x["valid"],4))
        out[method] = x
    return dict(pages=len(baseline), methods=out,
                passes=bool(out["joint30"]["gain_ci95"][0]>0 and out["joint30"]["false"]<out["local"]["false"]))


def run(scores,output):
    rows = []
    results = {}
    with open(ROOT/"S04/pages.csv") as f:
        samples = list(csv.DictReader(f))
    for group,n in (("D3",100),("D2",20)):
        subset = [r for r in samples if r["group"]==group]
        if len(subset)!=n or len(set(r["page"] for r in subset))!=n:
            raise ValueError("Missing or repeated pages")
        for r in subset:
            page = r["page"]
            s = np.load(Path(scores)/f"{group}_{page}.npy",allow_pickle=False)
            rows.extend(page_rows(s,group,page,r))
        results[group] = summary([r for r in rows if r["group"]==group])
    output = Path(output)
    output.mkdir(exist_ok=True,parents=True)
    (output/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    for group in results:
        # Store paired observations by method, suitable for a new bootstrap.
        for short in ("local","5","30"):
            with open(output/f"{group}_{short}.csv","w") as f:
                w = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
                w.writeheader()
                w.writerows(r for r in rows if r["group"]==group and r["method"].endswith(short))


if __name__=="__main__":
    run(*sys.argv[1:])
