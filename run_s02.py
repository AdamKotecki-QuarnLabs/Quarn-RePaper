"""Directional adjacency on shuffled, upright strips from one page at a time."""
import argparse
import io
import json
import time
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import fft
from scipy.ndimage import uniform_filter1d

from check_s01c import digest


def profiles(mask, gray):
    # The shape channel only reads the binary mask. Remove damaged tips.
    h, w = mask.shape
    if w < 15 or h < 800 or gray.shape != mask.shape:
        raise ValueError("Invalid strip dimensions")
    left = mask.argmax(axis=1)
    right = w - 1 - mask[:, ::-1].argmax(axis=1)
    rows = np.flatnonzero((right - left >= 24) & mask.any(axis=1))
    if len(rows) < h / 2:
        raise ValueError("Strip too narrow or empty")
    y = np.arange(rows[0] + 100, rows[-1] - 99)
    y = y[:len(y) // 4 * 4]
    def side(x, sign):
        edge = np.interp(y, rows, x[rows])
        cols = edge.astype(int)[:, None] + sign * np.arange(3, 11)
        band = gray[y[:, None], cols].astype(float)
        ink = np.maximum(215 - band, 0).mean(axis=1)
        return np.stack((edge, ink)).reshape(2, -1, 4).mean(axis=2)
    return np.stack((side(left, 1), side(right, -1)))


def scores(features):
    length = min(f.shape[-1] for f in features)
    x = np.stack([f[..., :length] for f in features])
    x -= uniform_filter1d(x, size=33, axis=-1)
    x /= np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)
    # Zero padding avoids matching the top to the bottom.
    n = fft.next_fast_len(length + 41)
    left, right = fft.rfft(x.astype(np.float32), n=n, axis=-1).transpose(1, 0, 2, 3)
    cc = fft.irfft(right[:, None] * left[None].conj(), n=n, axis=-1)
    best = np.maximum(cc[..., :41].max(axis=-1), cc[..., -40:].max(axis=-1))
    return dict(shape=best[..., 0], ink=best[..., 1], combined=best.mean(axis=-1))


def chain(score):
    n = len(score)
    succ, pred = {}, {}
    for idx in np.argsort(-score.ravel(), kind="stable"):
        a, b = divmod(int(idx), n)
        if a == b or a in succ or b in pred:
            continue
        end = b
        while end in succ:
            end = succ[end]
        if end == a:
            continue
        succ[a], pred[b] = b, a
        if len(succ) == n - 1:
            break
    out = [next(i for i in range(n) if i not in pred)]
    while out[-1] in succ:
        out.append(succ[out[-1]])
    if len(set(out)) != n:
        raise ValueError("Incomplete chain")
    return out


def evaluate(z, keys, rng):
    n = len(keys)
    order = rng.permutation(n)
    data = []
    for i in order:
        key = Path(keys[i])
        mask = str(key.parent.parent / 'masks' / (key.stem + '.npy'))
        m = np.load(io.BytesIO(z.read(mask)), allow_pickle=False)
        with Image.open(io.BytesIO(z.read(str(key)))) as im:
            data.append(profiles(m, np.array(im.convert("L"))))
    result = dict(n=n)
    for mode, matrix in scores(data).items():
        diff = np.diff(order[chain(matrix)])
        result[mode] = int((diff == 1).sum())
        result[mode + "_reverse"] = int((diff == -1).sum())
    return result


def summarize(rows):
    n = np.array([r["n"] for r in rows])
    links = n - 1
    total = int(links.sum())
    values = {k: np.array([r[k] for r in rows]) for k in rows[0] if k != "n"}
    values["random"] = links / n
    summary = dict(pages=len(n), strips=int(n.sum()), links=total)
    for k, v in values.items():
        summary[k] = dict(correct=round(float(v.sum()), 5), percent=round(100*v.sum()/total, 3))
        if k != "random":
            summary[k]["perfect_pages"] = int((v == links).sum())
    ids = np.random.default_rng(20261216).integers(len(rows), size=(10000, len(rows)))
    for a, b in [("shape", "random"), ("shape", "shape_reverse"), ("combined", "ink"), ("ink", "random")]:
        diff = values[a] - values[b]
        boot = 100 * diff[ids].sum(axis=1) / links[ids].sum(axis=1)
        summary[a + "_minus_" + b] = dict(pp=round(100*diff.sum()/total, 3),
                                         ci95=np.quantile(boot, [.025, .975]).round(3).tolist())
    return summary


def run(source, group, seed=20261216):
    ref = Path(__file__).parent / "docs/S01c/results.json"
    previous = json.loads(ref.read_text())
    if digest(source) != previous["sha256"]:
        raise ValueError("Wrong archive")
    rng = np.random.default_rng(seed)
    t = time.perf_counter()
    pages = {}
    with zipfile.ZipFile(source) as z:
        prefix = f"datasets/{group}/mechanical/"
        for name in sorted(z.namelist()):
            if name.startswith(prefix) and "/strips/" in name and name.endswith((".jpg", ".jpeg")):
                pages.setdefault(name.split("/")[3], []).append(name)
        results = {page: evaluate(z, keys, rng) for page, keys in pages.items()}
    elapsed = time.perf_counter() - t
    summary = summarize(list(results.values()))
    if any(summary[k] != previous["groups"][group][k] for k in ("pages", "strips")):
        raise ValueError("Unexpected corpus size")
    return dict(group=group, seed=seed, seconds=round(elapsed, 2), summary=summary, pages=results)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("group", choices=["D2", "D3"])
    cli.add_argument("--seed", type=int, default=20261216)
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.group, args.seed), indent=2))
