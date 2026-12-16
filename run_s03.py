"""Hybrid cross-cut benchmark. Only the longitudinal contours are physical."""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(name, "1")

import argparse
import json
from pathlib import Path
import zipfile

import numpy as np
from scipy.ndimage import uniform_filter1d
from run_s02b import digest, load_masks

SEED = 20261216
MM = (4, 6, 8, 12, 16, 20, 24, 28, 32, 40)
STEP = 4 * 25.4 / 300
SPAN, CAL = 426, 200
MODES = ("grid", "staggered")


def offsets(x):
    """Estimate origin differences using known neighbours in the calibration region."""
    def norm(f):
        f = f - uniform_filter1d(f, 33, axis=-1)
        return f / np.maximum(np.linalg.norm(f, axis=-1, keepdims=True), 1e-8)
    a, b = norm(x[:-1, 1]), norm(x[1:, 0])
    c = np.array([np.sum(a[:, 40:-40]*b[:, 40+j:b.shape[1]-40+j], axis=1)
                  for j in range(-40, 41)])
    return np.r_[0, np.cumsum(np.argmax(c, axis=0)-40)]


def crop(x, correct, origin=None):
    if origin is None:
        origin = offsets(x[:, :, :CAL]) if correct else np.zeros(len(x), dtype=int)
    room = x.shape[-1] - CAL - np.ptp(origin)
    if room < SPAN:
        raise ValueError("Insufficient independent evaluation area")
    start = CAL + (room-SPAN)//2 + origin - origin.min()
    return np.stack([f[:, i:i+SPAN] for f, i in zip(x, start)])


def layout(x, length, mode):
    if mode not in MODES or length % 2 or length < 12:
        raise ValueError("Invalid grid")
    n, _, span = x.shape
    half = length//2
    rows = (span-half)//length
    if rows < 3 or n < 2:
        raise ValueError("Not enough pieces")
    mid = rows//2
    starts = np.full(n, (span-rows*length-half)//2, dtype=int)
    if mode == "staggered":
        starts[1::2] += half
    tiles = np.stack([f[:, s:s+rows*length].reshape(2, rows, length)
                      for f, s in zip(x, starts)])
    source = np.arange(n-1)*rows + mid
    target = source + rows
    if mode == "staggered":
        upper = target - (np.arange(n-1) % 2 == 0)
        targets = np.stack([upper, upper+1])
    else:
        targets = target[None]
    return tiles, source, targets


def normal(x):
    y = x.astype(float) - x.mean(axis=-1, keepdims=True)
    t = np.arange(x.shape[-1], dtype=float)
    t -= t.mean()
    y -= ((y @ t)/(t @ t))[:, None] * t
    scale = np.linalg.norm(y, axis=1, keepdims=True)
    return np.divide(y, scale, out=np.zeros_like(y), where=scale > 1e-8)


def compare(query, candidates):
    a, b = normal(query), normal(candidates)
    out = a @ b.T
    for lag in range(1, min(6, a.shape[-1]//5)+1):
        np.maximum(out, a[:, lag:] @ b[:, :-lag].T, out=out)
        np.maximum(out, a[:, :-lag] @ b[:, lag:].T, out=out)
    return out


def evaluate(tiles, source, targets, rng, metric=compare):
    n, _, rows, length = tiles.shape[:4]
    ids = rng.permutation(n*rows)
    query_ids = rng.permutation(len(source))
    q = source[query_ids]
    def side(index):
        return tiles[:, index].reshape(n*rows, length, *tiles.shape[4:])
    left = side(0)[ids]
    right = side(1)[q]
    if len(targets) == 1:
        inputs = [(right, left)]
    else:
        h = length//2
        inputs = [(right[:, :h], left[:, h:]), (right[:, h:], left[:, :h])]
    ranks = {"full": [], "fixed": []}
    for (a, b), true in zip(inputs, targets):
        score = metric(a, b)
        # Truth and row numbers enter only after scoring all anonymous candidates.
        score[q[:, None] == ids[None, :]] = -np.inf
        order = ids[np.argsort(-score, axis=1, kind="stable")]
        found = order == true[query_ids, None]
        if not np.all(found.sum(axis=1) == 1):
            raise ValueError("Missing or repeated key")
        central = np.abs(order % rows - rows//2) <= 1
        if not central[found].all():
            raise ValueError("Target outside control pool")
        ranks["full"].append(found.argmax(axis=1)+1)
        ranks["fixed"].append(central.cumsum(axis=1)[found])
    return {key: np.stack(value) for key, value in ranks.items()}


def page(x, group, page_number, correct):
    segment = crop(x, correct)
    result = {}
    for mm in MM:
        length = 2*round(mm/STEP/2)
        for mode in MODES:
            tiles, source, targets = layout(segment, length, mode)
            rng = np.random.default_rng([SEED, int(group[1:]), page_number, mm])
            ranks = evaluate(tiles, source, targets, rng)
            for pool, r in ranks.items():
                if not correct and pool == "fixed":
                    continue
                count = len(x)*(tiles.shape[2] if pool == "full" else 3)-1
                key = f"{mode}-{mm}-{pool if correct else 'unaligned'}"
                result[key] = (count, r)
    return result


def summarize(rows, ids):
    pool = np.array([n for n, _ in rows])
    sizes = np.array([r.size for _, r in rows])
    hits = np.array([(r == 1).sum() for _, r in rows])
    all_ranks = np.sort(np.concatenate([r.ravel() for _, r in rows]))
    all_hits = sum(int((r == 1).all(axis=0).sum()) for _, r in rows)
    boot = hits[ids].sum(axis=1)/sizes[ids].sum(axis=1)
    return dict(contacts=len(all_ranks), pieces=sum(r.shape[1] for _, r in rows),
                pool_min=int(pool.min()), pool_max=int(pool.max()),
                pool_median=float(np.median(pool)), random_pct=float(100*np.average(1/pool, weights=sizes)),
                hits=int(hits.sum()), top1_pct=float(100*hits.sum()/sizes.sum()),
                ci95=np.quantile(100*boot, [.025, .975]).round(4).tolist(),
                all_top1=all_hits, top5_pct=float(100*np.mean(all_ranks <= 5)),
                k95_pool=int(all_ranks[int(np.ceil(.95*len(all_ranks)))-1]))


def run(archive, group):
    reference = json.loads((Path(__file__).parent / "docs/S01c/results.json").read_text())
    if digest(archive) != reference["sha256"]:
        raise ValueError("Wrong archive")
    paths, pages, stats = {}, {}, {}
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
                paths.setdefault(name.split("/")[3], []).append(name)
        if len(paths) != reference["groups"][group]["pages"] or sum(map(len, paths.values())) != reference["groups"][group]["masks"]:
            raise ValueError("Incomplete group")
        for p, keys in paths.items():
            f = load_masks(z, keys)
            size = min(a.shape[-1] for a in f)
            x = np.stack([a[:, :size] for a in f])
            ab = offsets(x[:, :, :CAL])
            cd = offsets(x[:, :, -CAL:])
            stats[p] = dict(room=int(size-CAL-np.ptp(ab)),
                            stable=float(np.mean(abs(np.diff(ab-cd)) <= 2)))
            pages[p] = {k: v for flag in (True, False)
                        for k, v in page(x, group, int(p[1:]), flag).items()}
    ids = np.random.default_rng(SEED).integers(len(pages), size=(5000, len(pages)))
    report = {key: summarize([data[key] for data in pages.values()], ids)
              for key in next(iter(pages.values()))}
    config = {mm: dict(samples=2*round(mm/STEP/2), mm=2*round(mm/STEP/2)*STEP) for mm in MM}
    return dict(group=group, pages=len(pages), min_room=min(v["room"] for v in stats.values()),
                stable=float(np.mean([v["stable"] for v in stats.values()])),
                geometry=config, results=report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("group", choices=["D2", "D3"])
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.group), indent=2))
