"""Paired OCR verification at a fixed per-page acceptance count."""
import csv
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from run_s05 import truth, shuffle_ids, ROOT
from solve_s05 import solve, candidate_mask, reinforce
from control_s05 import verified_rhombi

SEED = 20261216
METHODS = ("geo4","base","ocr","lex")
REPS = 1000


def rank(v):
    return np.argsort(-v,kind="stable")


def evidence(s,rec):
    geo = solve(s,30)["geo"]
    closed = verified_rhombi(geo)
    d,i = np.where(geo>=0)
    j = geo[d,i]
    if rec.shape!=(len(j),7) or not np.array_equal(rec[:,:3],np.column_stack([d,i,j])):
        raise ValueError("S05 proposals changed or reordered")
    if not np.isfinite(rec).all() or (np.abs(rec[:,4])>1).any() or (np.abs(rec[:,6])>0.5).any():
        raise ValueError("Invalid evidence")
    yes = closed[d,i]>=0
    score = reinforce(s,candidate_mask(s,30))[d,i,j]+2*yes
    return (d,i,j),yes,score


def needed(ordered_correct,hits):
    """Diagnostic lower cutoff after exactly hits correct answers, with labels."""
    if hits==0:
        return 0
    return int(np.flatnonzero(ordered_correct)[hits-1]+1-hits)


def evaluate(s,rec,group,page,rng):
    (d,i,j),yes,score = evidence(s,rec)
    k = int(yes.sum())
    small = 9*k//10
    ranks = {"geo4":rank(yes.astype(int)), "base":rank(score),
             "ocr":rank(score+rec[:,4]), "lex":rank(score+rec[:,4]+rec[:,6])}
    # Negative control: preserve all OCR evidence within each page,
    # randomly reassign it to different proposals before selecting.
    random_ocr = rng.permuted(np.broadcast_to(rec[:,4],(REPS,len(j))),axis=1)
    random_idx = rank(score+random_ocr)[:,:k]
    y,_ = truth(shuffle_ids(group,page,s.shape[-1]))
    ok = y[d,i]==j
    target = int(ok[yes].sum())
    record = dict(group=group,page=page,valid=int((y>=0).sum()),geo=len(j),
                  geo_hits=int(ok.sum()),n=k,n90=small,
                  read=int((rec[:,3]>0).sum()),words=int(rec[:,3].sum()),
                  lex_read=int((rec[:,5]>0).sum()),lex_words=int(rec[:,5].sum()),
                  read_bad=int(((rec[:,3]>0)&~ok).sum()))
    base = np.zeros(len(ok),bool)
    base[ranks["base"][:k]] = True
    for name,p in ranks.items():
        hit = ok[p]
        record[name] = int(hit[:k].sum())
        if name!="geo4":
            record[name+"_90"] = int(hit[:small].sum())
            record[name+"_eq_errors"] = needed(hit,target)
        if name in ("ocr","lex"):
            select = np.zeros(len(ok),bool)
            select[p[:k]] = True
            record[name+"_in"] = int((select & ~base).sum())
            record[name+"_gained"] = int((select & ~base & ok).sum())
            record[name+"_lost"] = int((base & ~select & ok).sum())
    return record,ok[random_idx].sum(1)


def summarize(rows,shuffle_hits):
    total = {k:sum(r[k] for r in rows) for k in rows[0] if k not in ("group","page")}
    boot = np.random.default_rng(SEED).integers(len(rows),size=(5000,len(rows)))
    def diff(a,b,count):
        delta = np.array([r[a]-r[b] for r in rows])
        denom = np.array([r[count] for r in rows])[boot].sum(1)
        means = 100*delta[boot].sum(1)/denom
        return dict(net=int(delta.sum()),gain_pp=round(100*int(delta.sum())/total[count],5),
                    ci95=np.quantile(means,[.025,.975]).round(5).tolist(),
                    wins=int((delta>0).sum()),losses=int((delta<0).sum()))
    comp = {}
    for a,b in (("ocr","base"),("lex","ocr"),("lex","base"),("ocr","geo4"),("base","geo4"),("lex","geo4")):
        comp[a+"_vs_"+b] = diff(a,b,"n")
        if b!="geo4":
            comp[a+"_vs_"+b+"_90"] = diff(a+"_90",b+"_90","n90")
    return dict(pages=len(rows),empty_quota=sum(r["n"]==0 for r in rows),
                totals=total, comparisons=comp,
                shuffled=dict(n=REPS,median_hits=float(np.median(shuffle_hits)),
                              interval=np.quantile(shuffle_hits,[.025,.975]).tolist(),
                              at_least_observed=int((shuffle_hits>=total["ocr"]).sum())))


def run(scores,ocr,output):
    output = Path(output)
    output.mkdir(exist_ok=True,parents=True)
    old = json.loads((ROOT/"S05/control.json").read_text())
    out,manifest = {},{}
    for group in ("D3","D2"):
        rng = np.random.default_rng(SEED+int(group[1]))
        rows = []
        randomized = np.zeros(REPS,dtype=int)
        for number in range(1,old[group]["pages"]+1):
            page = f"D{number:03}"
            path = Path(ocr)/f"{group}_{page}.npy"
            manifest[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            a = np.load(path,allow_pickle=False)
            s = np.load(Path(scores)/path.name,allow_pickle=False)
            record,shuffled = evaluate(s,a,group,page,rng)
            randomized += shuffled
            rows.append(record)
        out[group] = summarize(rows,randomized)
        t = out[group]["totals"]
        for key in ("geo","geo4"):
            r = old[group][key]
            count,hits = ("geo","geo_hits") if key=="geo" else ("n","geo4")
            if (t[count],t[hits],t["valid"])!=(r["hits"]+r["errors"],r["hits"],r["valid"]):
                raise ValueError("S05 mismatch")
        with open(output/(group+".csv"),"w") as f:
            w = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    out["ocr_pass"] = (out["D3"]["comparisons"]["ocr_vs_base"]["ci95"][0]>0
                       and out["D2"]["comparisons"]["ocr_vs_base"]["net"]>0)
    out["replace_geo4"] = out["ocr_pass"] and all(out[g]["comparisons"]["ocr_vs_geo4"]["net"]>0 for g in ("D3","D2"))
    for name,data in (("results",out),("hashes",manifest)):
        (output/(name+".json")).write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
