"""Exploratory S02b controls, defined after the primary comparison."""
import argparse
import json
from pathlib import Path
import zipfile

import numpy as np
from run_s02b import (SEED, digest, load_masks, similarity, split, offset, measure, pairs)


def other_pair(a, b):
    (at, bt), (ab, bb) = split(a, b)
    core = np.arange(4, min(len(a), len(b)) - 5)
    d = offset(similarity(at[:-1, 1], bt[1:, 0]), core)
    mat = similarity(ab[:-1, 1], bb[1:, 0])[np.ix_(core, core+d)]
    return measure(mat)["far"]


def resample(pages, runs=12):
    values = []
    for seed in range(SEED + 1, SEED + 1 + runs):
        values.append(float(np.mean([other_pair(pages[i], pages[j])
                                    for x, y in pairs(pages, seed)
                                    for i, j in ((x, y), (y, x))])))
    return dict(values=values, mean=float(np.mean(values)), minimum=min(values), maximum=max(values))


def hard_negatives(pages, size=600, block=12):
    # Group labels only for evaluation. All competitors have the same profile length.
    samples, owner, has_next = [], [], []
    for i, page in enumerate(pages.values()):
        for j, f in enumerate(page):
            start = (f.shape[-1] - size) // 2
            if start < 0:
                raise ValueError("Short profile")
            samples.append(f[:, start:start+size])
            owner.append(i)
            has_next.append(j+1 < len(page))
    owner = np.array(owner)
    x = np.stack(samples)
    query = np.flatnonzero(has_next)
    totals = dict(queries=len(query), true_beats_cross=0, best_in_page=0, best_overall=0,
                  best_other_page=0, ties=0)
    margin = []
    for k in range(0, len(query), block):
        q = query[k:k+block]
        scores = similarity(x[q, 1], x[:, 0])
        idx = np.arange(len(q))
        scores[idx, q] = -np.inf
        true = scores[idx, q+1].copy()
        scores[idx, q+1] = -np.inf
        local = owner[q, None] == owner[None, :]
        cross = np.where(local, -np.inf, scores).max(axis=1)
        other = np.where(local, scores, -np.inf).max(axis=1)
        totals["true_beats_cross"] += int((true > cross).sum())
        totals["best_in_page"] += int((true > other).sum())
        totals["best_overall"] += int((true > np.maximum(cross, other)).sum())
        totals["best_other_page"] += int((cross > np.maximum(true, other)).sum())
        totals["ties"] += int((true == np.maximum(cross, other)).sum())
        margin.extend((true - cross).tolist())
    totals["median_margin_vs_cross"] = float(np.median(margin))
    return dict(strips=len(x), bins=size, **totals)


def run(archive, group):
    ref = json.loads((Path(__file__).parent / "docs/S01c/results.json").read_text())
    if digest(archive) != ref["sha256"]:
        raise ValueError("Wrong archive")
    paths = {}
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
                paths.setdefault(name.split("/")[3], []).append(name)
        pages = {k: load_masks(z, v) for k, v in paths.items()}
    return dict(group=group, sensitivity=resample(pages), retrieval=hard_negatives(pages))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("group", choices=["D2", "D3"])
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.group), indent=2))
