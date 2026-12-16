"""Additional D3 falsification check: replace right profiles within parity."""
import argparse
import json
from pathlib import Path
import tempfile
import zipfile
import numpy as np
from features_s04 import SEED, ROOT, candidate_block, windows, load_page, digest
from model_s04 import folds, get
from run_s04 import evaluate_batch


def scramble(tiles, rng):
    n, _, rows = tiles.shape[:3]
    if n < 5:
        raise ValueError("Not enough columns")
    out = tiles.copy()
    for parity in [0, 1]:
        ids = rng.permutation(np.arange(parity, n-1, 2))
        out[ids, 1, rows//2] = tiles[np.roll(ids, 1), 1, rows//2]
    return out


def control(archive, cache, weights):
    ref = json.loads((ROOT / "S01c/results.json").read_text())
    if digest(archive) != ref["sha256"]:
        raise ValueError("Unexpected archive")
    rng = np.random.default_rng(SEED+311)
    hits = count = 0
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as d:
        for label, _, group, pages in folds():
            if group != "D3":
                continue
            for page in pages:
                keys = [k for k in z.namelist() if k.startswith(f"datasets/D3/mechanical/{page}/masks/")
                        and k.endswith(".npy")]
                tiles, q, t = windows(load_page(z, keys, group))
                orig, labels = get(cache, group, page)
                x, y = candidate_block(tiles, q, t, group, page)
                if not np.array_equal(x, orig) or not np.array_equal(y, labels):
                    raise ValueError("Reproduction failed")
                x, fake_labels = candidate_block(scramble(tiles, rng), q, t, group, page)
                if not np.array_equal(fake_labels, labels):
                    raise ValueError("Changed evaluation key")
                np.savez(Path(d)/f"D3_{page}.npz", x=x, y=y)
            model = json.loads((Path(weights)/f"full_{label}.json").read_text())
            rec = evaluate_batch(d, group, pages, dict(full=model))
            for row in rec.values():
                hits += int((row["full"]==1).sum())
                count += row["full"].size
    return dict(control="D3 right edge reassignment within parity", hits=hits,
                contacts=count, percent=100*hits/count)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("cache")
    cli.add_argument("models")
    args = cli.parse_args()
    print(json.dumps(control(args.archive, args.cache, args.models), indent=2))
