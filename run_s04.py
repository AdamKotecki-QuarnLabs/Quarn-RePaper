"""Paired page-held-out S04 evaluation. Model files live in the project backup."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from features_s04 import BASE, BASE_INDICES, ROOT, SEED
from model_s04 import folds, get, predict

METHODS = BASE + ("coarse", "full")


def ranks(score, y):
    if score.shape != y.shape or not np.all(y.sum(axis=-1)==1):
        raise ValueError("Invalid candidate sets")
    order = np.argsort(-score, axis=-1, kind="stable")
    return np.take_along_axis(y, order, axis=-1).argmax(axis=-1) + 1


def evaluate_batch(cache, group, pages, models):
    refs, blocks, sizes = {}, [], []
    for page in pages:
        x, y = get(cache, group, page)
        refs[page] = {k:ranks(x[..., idx], y) for k, idx in zip(BASE, BASE_INDICES)}
        blocks.append(x.reshape(-1, x.shape[-1]))
        sizes.append(y.shape)
    data = np.concatenate(blocks)
    for name, model in models.items():
        scores = predict(model, data[:, :model["nfeatures"]])
        pos = 0
        for p, shape in zip(pages, sizes):
            y = get(cache, group, p)[1]
            end = pos+int(np.prod(shape))
            refs[p][name] = ranks(scores[pos:end].reshape(shape), y)
            pos = end
        if pos != len(scores):
            raise ValueError("Unused scores")
    return refs


def interval(boot):
    return np.quantile(boot, [.025, .975]).round(4).tolist()


def summarize(pages):
    rows = list(pages.values())
    count = np.array([r["full"].size for r in rows])
    hits = np.array([[np.count_nonzero(r[k]==1) for r in rows] for k in METHODS])
    ids = np.random.default_rng(SEED).integers(len(rows), size=(5000, len(rows)))
    boot = 100*hits[:, ids].sum(axis=-1)/count[ids].sum(axis=-1)
    point = 100*hits.sum(axis=1)/count.sum()
    best = int(point[:len(BASE)].argmax())
    answer = {}
    for i, method in enumerate(METHODS):
        r = np.concatenate([row[method] for row in rows], axis=1)
        answer[method] = dict(hits=int((r==1).sum()), top1_pct=float(point[i]),
                              ci95=interval(boot[i]), both=int((r==1).all(axis=0).sum()),
                              top5_pct=float(100*np.mean(r<=5)),
                              k95=int(np.sort(r.ravel())[int(np.ceil(r.size*.95))-1]))
    delta = boot[-1]-boot[:len(BASE)].max(axis=0)
    improvement = interval(delta)
    return dict(pages=len(rows), contacts=int(count.sum()), methods=answer,
                best_rule=METHODS[best], gain_pp=float(point[-1]-point[best]),
                gain_ci95=improvement, gain_vs_joint_pp=float(point[-1]-point[1]),
                gain_vs_joint_ci95=interval(boot[-1]-boot[1]),
                gain_vs_coarse_pp=float(point[-1]-point[-2]),
                gain_vs_coarse_ci95=interval(boot[-1]-boot[-2]),
                won_pages=int((hits[-1]>hits[best]).sum()),
                lost_pages=int((hits[-1]<hits[best]).sum()), passes=bool(improvement[0]>0))


def verify(group, result):
    ref = ROOT / "S03"
    base = "D3" if group=="raw" else group
    variant = "unaligned" if group=="raw" else "full"
    checks = {"shape":json.loads((ref / f"{base}.json").read_text())["results"][f"staggered-28-{variant}"]}
    if group != "raw":
        checks["joint"] = json.loads((ref / f"ink_{base}.json").read_text())["results"]["staggered-28-joint"]
    for k, record in checks.items():
        observed = result["methods"][k]
        if (record["hits"], record["all_top1"], record["k95_pool"]) != (observed["hits"], observed["both"], observed["k95"]):
            raise ValueError("S03 mismatch: "+k+" "+group)


def run(cache, weights, output):
    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)
    records = {g:{} for g in ("D3", "D2", "raw")}
    manifest, splits = {}, {}
    for label, train, group, test in folds():
        models = {}
        for name in ("coarse", "full"):
            path = Path(weights) / f"{name}_{label}.json"
            m = json.loads(path.read_text())
            if m["source"]!="D3" or m["training"]!=train or label!=m["fold"]:
                raise ValueError("Training manifest mismatch")
            manifest[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            models[name] = m
        for cat in (["D3", "raw"] if group=="D3" else ["D2"]):
            if set(test) & set(records[cat]):
                raise ValueError("Repeated evaluation")
            r = evaluate_batch(cache, cat, test, models)
            records[cat].update(r)
            splits.update({(cat, p):label for p in test})
        print("Evaluated", label, flush=True)
    summary = {}
    with open(output/"pages.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["group", "page", "fold", "contacts", *METHODS, "full_both", "full_top5"])
        for g, rec in records.items():
            summary[g] = summarize(rec)
            verify(g, summary[g])
            for p, row in sorted(rec.items()):
                writer.writerow([g, p, splits[g,p], row["full"].size,
                                 *[int((row[k]==1).sum()) for k in METHODS],
                                 int((row["full"]==1).all(axis=0).sum()), int((row["full"]<=5).sum())])
    for key, data in [("results",summary), ("weights",manifest)]:
        (output / (key+".json")).write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache")
    cli.add_argument("weights")
    cli.add_argument("output")
    args = cli.parse_args()
    run(args.cache, args.weights, args.output)
