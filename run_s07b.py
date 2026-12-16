"""Paired group and full-layout evaluation, CUMCM kept separate."""
from collections import Counter
import csv
from io import BytesIO
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from PIL import Image
from features_s04 import digest,ROOT
from run_s07 import load_images,read_key,shuffle,SEED,SHAPE,N,questions
from transfer_s07 import split_pair
from control_s07 import accuracy
from assemble_s07 import edge_matrices
from rollback_s07b import canonical,proposals,rollback,pack


def examples(archive,shift=0):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    with zipfile.ZipFile(archive) as z:
        def load(i):
            with Image.open(BytesIO(z.read(f"datasets/D2/integral/D{i:03}.TIF"))) as im:
                return np.array(im.convert("L"))
        for i in range(1,21,2):
            j = (i-1+2*shift)%20+2
            x,inv = shuffle(split_pair(load(i),load(j)),SEED+i)
            yield f"{i:02}-{j:02}",x,inv[np.arange(0,2*N,2).reshape(SHAPE)]


def truth(grid):
    return {canonical(axis,int(i),int(j)) for axis,name in enumerate(("right","down"))
            for i,j in zip(*questions(grid,name))}


def clusters(edges,n):
    adj = [set() for _ in range(n)]
    for axis,i,j in edges:
        adj[i//2].add(j//2)
        adj[j//2].add(i//2)
    seen = set()
    for i in range(n):
        if i in seen:
            continue
        group = set()
        todo = [i]
        while todo:
            u = todo.pop()
            if u not in group:
                group.add(u)
                todo.extend(adj[u]-group)
        seen.update(group)
        yield group


def stats(edges,valid,n):
    bad = set(edges)-valid
    faulty = {i//2 for _,i,_ in bad}
    sizes = [len(c) if c.isdisjoint(faulty) else -len(c) for c in clusters(edges,n)]
    return dict(correct=len(edges)-len(bad),errors=len(bad),groups=len(sizes),
                corrupt=sum(v<0 for v in sizes),isolated=sizes.count(1),
                clean4=sum(v for v in sizes if v>=4),largest=max([s for s in sizes if s>=2] or [0]))


def solution(g,status,key):
    if g is None:
        return dict(status=status,positions=None)
    pos = accuracy(g,key)["position"]
    return dict(status="perfect" if pos==key.size else "wrong",positions=pos)


def evaluate(name,x,key,compare=True):
    costs = edge_matrices(x)
    edges = proposals(costs)
    keep,removed,parts = rollback(edges,len(x)//2)
    g,status = pack(x,costs,parts)
    order = np.random.default_rng(SEED).permutation(len(edges))
    control = rollback([edges[k] for k in order],len(x)//2)[0]
    valid = truth(key)
    out = dict(pair=name,raw=stats(edges,valid,key.size),random=stats(control,valid,key.size),
               ranked=stats(keep,valid,key.size),layout=solution(g,status,key),
               rejected=dict(Counter(removed.values())),lost=len(set(removed)&valid),
               fixed=len(set(removed)-valid))
    if compare:
        if sum(map(len,parts))!=key.size or len(keep)+len(removed)!=len(edges):
            raise ValueError("Accounting error")
        for r in (out["raw"],out["ranked"],out["random"]):
            if r["correct"]>len(valid):
                raise ValueError("Duplicate links")
    return out


def totals(rows):
    out = {}
    for method in ("raw","random","ranked"):
        r = [a[method] for a in rows]
        out[method] = {k:sum(item[k] for item in r) for k in r[0] if k!="largest"}
        out[method]["median_largest"] = float(np.median([item["largest"] for item in r]))
    out["layout"] = dict(Counter(a["layout"]["status"] for a in rows))
    out["rejected"] = dict(sum((Counter(a["rejected"]) for a in rows),Counter()))
    delta = np.array([a["ranked"]["largest"]-a["raw"]["largest"] for a in rows])
    boot = np.random.default_rng(SEED).integers(len(rows),size=(5000,len(rows)))
    out["largest_gain"] = dict(mean=float(delta.mean()),wins=int((delta>0).sum()),
                               losses=int((delta<0).sum()),ci95=np.quantile(delta[boot].mean(1),[.025,.975]).round(3).tolist())
    return out


def run(archive,folder,paper,dest):
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    rows = [evaluate(*case) for case in examples(archive)]
    stats_d2 = totals(rows)
    x,inv = shuffle(load_images(folder))
    cumcm = evaluate("CUMCM",x,inv[read_key(folder,paper)])
    a,b = stats_d2["raw"],stats_d2["ranked"]
    passed = (b["median_largest"]>a["median_largest"] and b["clean4"]>a["clean4"]
              and b["errors"]<=a["errors"] and cumcm["layout"]["status"]=="perfect")
    result = dict(d2=stats_d2,cumcm=cumcm,passed=passed,pages=rows)
    (dest/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    with (dest/"pages.csv").open("w") as f:
        keys = ["pair","method",*rows[0]["raw"].keys(),"status","positions"]
        w = csv.DictWriter(f,fieldnames=keys,lineterminator="\n")
        w.writeheader()
        for row in rows+[cumcm]:
            for method in ("raw","random","ranked"):
                w.writerow(dict(pair=row["pair"],method=method,**row[method],
                                **(row["layout"] if method=="ranked" else {})))
    print(json.dumps(stats_d2),cumcm["layout"],passed)


if __name__=="__main__":
    run(*sys.argv[1:])
