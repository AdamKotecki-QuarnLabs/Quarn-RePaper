"""Anonymous local features for the S03 shifted-grid benchmark, at 4 px and 1 px."""
import io
import json
import hashlib
from pathlib import Path
import zipfile
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d
from run_s02 import profiles
from run_s03 import SEED, CAL, SPAN, layout, normal, offsets, digest

ROOT = Path(__file__).parent / "docs"
SIZE = 82
COARSE = 19
BASE = ("shape", "joint", "fine_shape", "fine_joint")
# Columns for the original two scores, then for the dense pair of scores.
BASE_INDICES = [0, 2, COARSE, COARSE+2]


def split_pages():
    saved = json.loads((ROOT / "S04/split.json").read_text())
    ids = [f"D{i:03}" for i in range(1, 101)]
    if saved["D3"] != np.random.default_rng(SEED).permutation(ids).reshape(5, 20).tolist():
        raise ValueError("Changed D3 split")
    if saved["D2"] != ids[:20]:
        raise ValueError("Changed D2 split")
    return saved


def fine(mask, gray):
    left = mask.argmax(axis=1)
    right = mask.shape[1] - 1 - mask[:, ::-1].argmax(axis=1)
    rows = np.flatnonzero((right-left >= 24) & mask.any(axis=1))
    y = np.arange(rows[0]+100, rows[-1]-99)
    y = y[:len(y)//4*4]

    def side(x, sign):
        edge = np.interp(y, rows, x[rows])
        cols = edge.astype(int)[:, None] + sign*np.arange(1, 5)
        band = gray[y[:, None], cols].astype(float)
        return np.stack((edge, np.maximum(215-band, 0).mean(axis=1)), axis=1)
    return np.stack((side(left, 1), side(right, -1)))


def load_page(z, keys, group):
    strips = []
    for key in sorted(keys):
        mask = np.load(io.BytesIO(z.read(key)), allow_pickle=False)
        photo = key.replace("/masks/", "/strips/")[:-4] + (".jpeg" if group == "D2" else ".jpg")
        with Image.open(io.BytesIO(z.read(photo))) as im:
            gray = np.asarray(im.convert("L"))
        old = profiles(mask, gray).transpose(0, 2, 1)
        raw = fine(mask, gray).reshape(2, old.shape[1], 8)
        strips.append(np.concatenate([old, raw], axis=-1))
    length = min(s.shape[1] for s in strips)
    return np.stack([s[:, :length] for s in strips])


def windows(x, calibrated=True):
    # The origin uses no rows from the subsequent test fragment.
    delta = offsets(x[:, :, :CAL, 0]) if calibrated else np.zeros(len(x), dtype=int)
    room = x.shape[2]-CAL-np.ptp(delta)
    if room < SPAN:
        raise ValueError("Calibration overlap")
    starts = CAL+(room-SPAN)//2+delta-delta.min()
    region = np.stack([a[:, s:s+SPAN] for a, s in zip(x, starts)])
    items = [layout(region[..., i], SIZE, "staggered") for i in range(region.shape[3])]
    return np.stack([v[0] for v in items], axis=-1), items[0][1], items[0][2]


def correlations(a, b, limit):
    left, right = normal(a), normal(b)
    scores = [left @ right.T]
    for k in range(1, limit+1):
        scores.extend([left[:, k:] @ right[:, :-k].T, left[:, :-k] @ right[:, k:].T])
    return np.stack(scores, axis=-1)


def paired(a, b, limit):
    shape = correlations(a[..., 0], b[..., 0], limit)
    ink = correlations(a[..., 1], b[..., 1], limit)
    joint = (shape+ink)*.5
    def at(x, y):
        return np.take_along_axis(x, y.argmax(axis=-1)[..., None], axis=-1)[..., 0]
    def distance(x):
        return ((x.argmax(axis=-1)+1)//2) / limit
    def strength(x):
        e = x[..., 0]
        t = np.arange(e.shape[1])
        t = t-t.mean()
        residual = e - ((e@t)/(t@t))[:, None]*t
        return np.std(residual, axis=1), x[..., 1].mean(axis=1)
    f = [shape.max(-1), ink.max(-1), joint.max(-1),
         shape[..., 0], ink[..., 0], at(ink, shape), at(shape, ink),
         shape.std(-1), ink.std(-1), distance(shape), distance(ink), distance(joint),
         joint.max(-1) - joint.mean(-1)]
    for l, r in zip(strength(a), strength(b)):
        low = np.minimum(l[:, None], r[None])
        high = np.maximum(l[:, None], r[None])
        f.extend([low, high, low/(high+1e-6)])
    if len(f) != COARSE:
        raise ValueError("Unexpected feature count")
    return f


def features(a, b):
    """Only two sets of anonymous profiles. No page, coordinates, key or order."""
    def dense(x):
        v = x[..., 2:].reshape(len(x), -1, 2).copy()
        v[..., 0] -= uniform_filter1d(v[..., 0], 33, axis=1)
        return v
    old = paired(a[..., :2], b[..., :2], 6)
    u, v = dense(a), dense(b)
    detail = paired(u, v, 24)
    grad = correlations(np.diff(u[..., 0]), np.diff(v[..., 0]), 24)
    extra = [grad.max(-1), grad.std(-1), grad[..., 0],
             np.maximum(old[0], detail[0]), np.abs(old[0]-detail[0])]
    return np.stack(old+detail+extra, axis=-1)


def candidate_block(tiles, source, targets, group, page):
    rng = np.random.default_rng([SEED, int(group[1:]), int(page[1:]), 28])
    n, _, rows, size, channels = tiles.shape
    ids = rng.permutation(n*rows)
    query_ids = rng.permutation(len(source))
    q = source[query_ids]
    left = tiles[:, 0].reshape(-1, size, channels)[ids]
    right = tiles[:, 1].reshape(-1, size, channels)[q]
    h = size//2
    inputs = [(right[:, :h], left[:, h:]), (right[:, h:], left[:, :h])]
    # Remove only self. Identical remaining candidate order and ties as S03.
    keep = ids[None] != q[:, None]
    pairs = [features(a, b) for a, b in inputs]
    xx = np.stack([block[keep].reshape(len(q), len(ids)-1, -1) for block in pairs])
    yy = np.stack([(ids[None] == key[query_ids, None])[keep].reshape(len(q), -1) for key in targets])
    if not (yy.sum(axis=-1) == 1).all() or not np.isfinite(xx).all():
        raise ValueError("Bad features or labels")
    return xx, yy


def prepare(x, group, page, calibrated=True):
    return candidate_block(*windows(x, calibrated), group, page)


def extract(archive, dest):
    split = split_pages()
    ref = json.loads((ROOT / "S01c/results.json").read_text())
    if digest(archive) != ref["sha256"]:
        raise ValueError("Wrong archive")
    dest = Path(dest)
    dest.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(archive) as z:
        originals = json.loads(z.read("datasets/D3/mechanical/doc2image.json"))
        paths = ["datasets/"+originals[p] for fold in split["D3"] for p in fold]
        paths += [f"datasets/D2/integral/{p}.TIF" for p in split["D2"]]
        if len({hashlib.sha256(z.read(p)).digest() for p in paths}) != 120:
            raise ValueError("Repeated original")
        for group, pages in [("D3", sorted(originals)), ("D2", split["D2"])]:
            keys = {p:[] for p in pages}
            for name in z.namelist():
                if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
                    keys[name.split("/")[3]].append(name)
            if sum(map(len, keys.values())) != ref["groups"][group]["masks"]:
                raise ValueError("Unexpected corpus size")
            for number, (page, files) in enumerate(keys.items(), 1):
                x = load_page(z, files, group)
                xx, yy = prepare(x, group, page)
                np.savez(dest / f"{group}_{page}.npz", x=xx, y=yy)
                if group == "D3":
                    ux, uy = prepare(x, group, page, False)
                    if not np.array_equal(uy, yy):
                        raise ValueError("Changed key")
                    np.savez(dest / f"raw_{page}.npz", x=ux, y=uy)
                if number % 20 == 0:
                    print(group, number, flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("dest")
    args = parser.parse_args()
    extract(args.archive, args.dest)
