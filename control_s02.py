"""Exploratory controls after S02. No reading of the intensity images."""
import io
import json
import sys
import zipfile

import numpy as np
from run_s02 import profiles, scores, chain


def controls(z, group):
    rng = np.random.default_rng(8149)
    rng2 = np.random.default_rng(42)
    hits = dict(reshuffled=0, disrupted=0, same_side=0)
    total = pages = 0
    prefix = f"datasets/{group}/mechanical/"
    paths = {}
    for key in sorted(z.namelist()):
        if key.startswith(prefix) and "/masks/" in key and key.endswith(".npy"):
            paths.setdefault(key.split("/")[3], []).append(key)
    for keys in paths.values():
        n = len(keys)
        order = rng.permutation(n)
        total += n - 1
        pages += 1
        features = []
        for i in order:
            m = np.load(io.BytesIO(z.read(keys[i])), allow_pickle=False)
            features.append(profiles(m, np.full_like(m, 255)))
        for method in hits:
            items = [f.copy() for f in features]
            if method == "disrupted":
                for x in items:
                    # Roll both contours by a shared amount within each strip.
                    x[:] = np.roll(x, rng2.integers(x.shape[-1]), axis=-1)
            if method == "same_side":
                for x in items:
                    x[0] = x[1]
            predicted = chain(scores(items)["shape"])
            hits[method] += int((np.diff(order[predicted]) == 1).sum())
    return dict(pages=pages, links=total, correct=hits)


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[1]) as z:
        print(json.dumps({g: controls(z, g) for g in ("D2", "D3")}, indent=2))
