"""S02b: out-of-segment test of cross-page position information, masks only."""
import argparse
import io
import json
from pathlib import Path
import zipfile

import numpy as np
from scipy import fft
from scipy.ndimage import uniform_filter1d

from check_s01c import digest
from run_s02 import profiles


SEED = 20261216
SHIFTS = (0, -1, 1, -2, 2, -3, 3)


def pairs(names, seed=SEED):
    if len(set(names)) != len(names) or len(names) % 2:
        raise ValueError("Need distinct pages, even count")
    return np.random.default_rng(seed).permutation(sorted(names)).reshape(-1, 2).tolist()


def load_masks(z, keys):
    rows = []
    for key in sorted(keys):
        mask = np.load(io.BytesIO(z.read(key)), allow_pickle=False)
        rows.append(profiles(mask, np.full_like(mask, 255))[:, 0])
    return rows


def split(a, b):
    length = min(f.shape[1] for f in a + b)
    half = (length - 40) // 2
    if half <= 80:
        raise ValueError("Insufficient profile length")
    return tuple(tuple(np.stack([x[:, section] for x in page]) for page in (a, b))
                 for section in (slice(0, half), slice(length-half, length)))


def similarity(a, b):
    """Row i = right edge i of A. Column j = an edge of B. No page indices."""
    def spectrum(x):
        x = x - uniform_filter1d(x, size=33, axis=-1)
        x /= np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)
        return fft.rfft(x, n=fft.next_fast_len(x.shape[-1] + 41))
    n = fft.next_fast_len(a.shape[-1] + 41)
    cc = fft.irfft(spectrum(a)[:, None] * spectrum(b)[None].conj(), n=n)
    return np.maximum(cc[..., :41].max(axis=-1), cc[..., -40:].max(axis=-1))


def offset(top, core):
    return int(max(SHIFTS, key=lambda d: top[core, core+d].mean()))


def contrasts(n):
    dist = np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
    far = (dist >= 4) & (dist % 2 == 0)
    if not far.any(axis=1).all():
        # Short pages can have middle positions with no same-parity far control.
        if not far.any():
            raise ValueError("Too few positions")
    return far, dist == 2, dist % 2 == 0


def win(a, b):
    return (a > b).astype(float) + .5 * (a == b)


def measure(matrix):
    far, near, parity = contrasts(len(matrix))
    target = np.diag(matrix)[:, None]
    victories = win(target, matrix)
    best = np.where(parity, matrix, -np.inf).max(axis=1, keepdims=True)
    top = (target == best) / ((matrix == best) & parity).sum(axis=1, keepdims=True)
    return dict(far=float(victories[far].mean()), near=float(victories[near].mean()),
                match=float(np.broadcast_to(target, matrix.shape)[far].mean()),
                other=float(matrix[far].mean()), top1=float(top.mean()),
                chance=float((1/parity.sum(axis=1)).mean()))


def shuffled(matrix, rng):
    n = len(matrix)
    perms = np.tile(np.arange(n), (200, 1))
    for k in (0, 1):
        ids = np.arange(k, n, 2)
        perms[:, ids] = ids[rng.random((200, len(ids))).argsort(axis=1)]
    sims = matrix[np.arange(n)[None, :, None], perms[:, None, :]]
    winners = win(sims.diagonal(axis1=1, axis2=2)[:, :, None], sims)
    return float(winners[:, contrasts(n)[0]].mean())


def direction(a, b, rng):
    (at, bt), (ab, bb) = split(a, b)
    core = np.arange(4, min(len(a), len(b)) - 1 - 4)
    if len(core) < 6:
        raise ValueError("Core too short")
    def score(top, bottom):
        d = offset(top, core)
        mat = bottom[np.ix_(core, core+d)]
        return d, mat
    pos = similarity(ab[:-1, 1], ab[1:, 0])[np.ix_(core, core)]
    top = similarity(at[:-1, 1], bt[1:, 0])
    bottom = similarity(ab[:-1, 1], bb[1:, 0])
    d, actual = score(top, bottom)
    _, same = score(similarity(at[:-1, 1], bt[:-1, 1]),
                    similarity(ab[:-1, 1], bb[:-1, 1]))
    plain = bottom[np.ix_(core, core)]
    return dict(shift=d, positions=len(core), comparisons=int(contrasts(len(core))[0].sum()),
                **measure(actual), aligned_top=measure(top[np.ix_(core, core+d)])["far"],
                no_shift=measure(plain)["far"], same_side=measure(same)["far"],
                shuffled=shuffled(actual, rng), true=measure(pos)["far"],
                true_corr=measure(pos)["match"],
                true_vs_cross=float(win(pos.diagonal(), actual.diagonal()).mean()))


def summarize(rows):
    names = [k for k in rows[0]["ab"] if k not in ("positions", "shift", "comparisons")]
    ids = np.random.default_rng(SEED).integers(len(rows), size=(20000, len(rows)))
    summary = {}
    for key in names:
        sample = np.array([(row["ab"][key] + row["ba"][key]) / 2 for row in rows])
        low, high = np.quantile(sample[ids].mean(axis=1), [.025, .975])
        summary[key] = dict(mean=float(sample.mean()), low=float(low), high=float(high))
    counts = dict(pairs=len(rows), positions=2*sum(r["ab"]["positions"] for r in rows),
                  comparisons=2*sum(r["ab"]["comparisons"] for r in rows))
    return dict(**counts, metrics=summary, passed=bool(summary["far"]["low"] > .5))


def run(archive, group):
    ref = json.loads((Path(__file__).parent / "docs/S01c/results.json").read_text())
    if digest(archive) != ref["sha256"]:
        raise ValueError("Wrong archive")
    rng = np.random.default_rng(SEED + 1)
    results, paths = [], {}
    with zipfile.ZipFile(archive) as z:
        for key in z.namelist():
            if key.startswith(f"datasets/{group}/mechanical/") and "/masks/" in key and key.endswith(".npy"):
                paths.setdefault(key.split("/")[3], []).append(key)
        if len(paths) != ref["groups"][group]["pages"] or sum(map(len, paths.values())) != ref["groups"][group]["masks"]:
            raise ValueError("Incomplete group")
        for first, second in pairs(paths):
            a, b = [load_masks(z, paths[p]) for p in (first, second)]
            results.append(dict(pages=[first, second], ab=direction(a, b, rng), ba=direction(b, a, rng)))
    return dict(group=group, seed=SEED, summary=summarize(results), rows=results)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("group", choices=["D2", "D3"])
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.group), indent=2))
