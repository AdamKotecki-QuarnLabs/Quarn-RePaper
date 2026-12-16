"""Additional D2 check on the scans. Reference intensities are used for scoring only."""
import io
import json
import sys
import zipfile

import cv2
import numpy as np
from scipy import fft
from scipy.ndimage import uniform_filter1d
from run_s02 import profiles, scores, chain


def rgb(z, name):
    return cv2.imdecode(np.frombuffer(z.read(name), np.uint8), cv2.IMREAD_COLOR)


def fingerprint(img, m):
    ink = np.maximum(180.0 - cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 0)
    signal = (ink * m).sum(axis=1)
    signal -= uniform_filter1d(signal, 65)
    signal /= max(1e-8, np.linalg.norm(signal))
    return fft.rfft(signal, 8192)


def separate(im):
    fg = (cv2.subtract(im[:, :, 2], im[:, :, 0]) < 65).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9, 5), np.uint8))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    pieces = []
    for i, (x, y, w, h, area) in enumerate(stats[1:], 1):
        if h > 2600 and 68 <= area/h <= 110 and w >= 25:
            m = (labels[y:y+h, x:x+w] == i).astype(np.uint8)
            pieces.append((profiles(m, np.full_like(m, 255)), fingerprint(im[y:y+h, x:x+w], m)))
    return pieces


def page(z, doc, rng):
    src = "datasets/D2/"
    strips = [p for side in ("front", "back")
              for p in separate(rgb(z, src + f"scanned/{side}_{doc}.jpeg"))]
    rng.shuffle(strips)
    permutation = chain(scores([p[0] for p in strips])["shape"])
    # The permutation is frozen before looking up any file from mechanical/.
    keys = sorted(k for k in z.namelist() if k.startswith(src + f"mechanical/{doc}/masks/") and k.endswith(".npy"))
    refs = []
    for k in keys:
        im = rgb(z, k.replace("/masks/", "/strips/")[:-4] + ".jpeg")
        refs.append(fingerprint(im, np.load(io.BytesIO(z.read(k)), allow_pickle=False) > 0))
    corr = fft.irfft(np.stack([s[1] for s in strips])[:, None] * np.stack(refs)[None].conj(), axis=-1).max(axis=-1)
    ids = corr.argmax(axis=1)
    valid = (corr.max(axis=1) > .65) & ((corr.max(axis=1) - np.sort(corr, axis=1)[:, -2]) > .10)
    valid &= corr.argmax(axis=0)[ids] == np.arange(len(ids))
    ordered = np.where(valid, ids, -100)[permutation]
    possible = int((np.diff(np.sort(ordered)) == 1).sum())
    return dict(raw=len(strips), ref=len(keys), matched=int(valid.sum()), possible=possible,
                correct=int((np.diff(ordered) == 1).sum()))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    rng = np.random.default_rng(8149)
    with zipfile.ZipFile(sys.argv[1]) as z:
        rows = {f"D{i:03}": page(z, f"D{i:03}", rng) for i in range(1, 21)}
    totals = {k: sum(row[k] for row in rows.values()) for k in rows["D001"]}
    print(json.dumps(dict(totals=totals, pages=rows), indent=2))
