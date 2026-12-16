"""Score all anonymous fragments with frozen models. Keys stay in the evaluator."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np
from features_s04 import SEED, ROOT, features, windows, load_page, digest
from model_s04 import folds, predict

ROWS = 4


def shuffle_ids(group, page, n):
    return np.random.default_rng([SEED, int(group[1:]), int(page[1:]), 28]).permutation(n)


def all_features(tiles, ids):
    n, _, rows, size, channels = tiles.shape
    if rows != ROWS or size != 82:
        raise ValueError("S04 geometry expected")
    left = tiles[:, 0].reshape(n*rows, size, channels)[ids]
    right = tiles[:, 1].reshape(n*rows, size, channels)[ids]
    h = size//2
    return np.stack([features(right[:, :h], left[:, h:]), features(right[:, h:], left[:, :h])])


def save_batch(blocks, model, dest):
    x = np.concatenate([a.reshape(-1, a.shape[-1]) for _, a in blocks])
    logits = predict(model, x)
    start = 0
    for name, a in blocks:
        size = int(np.prod(a.shape[:-1]))
        s = logits[start:start+size].reshape(a.shape[:-1])
        for mat in s:
            np.fill_diagonal(mat, -np.inf)
        np.save(dest/name, s, allow_pickle=False)
        start += size
    if start != len(logits):
        raise ValueError("Unexpected trailing predictions")


def extract(archive, weights, output):
    if digest(archive) != json.loads((ROOT / "S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    manifest = json.loads((ROOT / "S04/weights.json").read_text())
    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(archive) as z:
        lookup = {}
        for k in z.namelist():
            if "/mechanical/" in k and "/masks/" in k and k.endswith(".npy"):
                fields = k.split("/")
                lookup.setdefault((fields[1], fields[3]), []).append(k)
        for label, train, group, pages in folds():
            path = Path(weights)/f"full_{label}.json"
            if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[path.name]:
                raise ValueError("Weights differ from S04")
            model = json.loads(path.read_text())
            if model["training"] != train or model["source"] != "D3" or (group == "D3" and set(pages) & set(train)):
                raise ValueError("Split mismatch")
            blocks = []
            for p in pages:
                tiles = windows(load_page(z, lookup[group, p], group))[0]
                ids = shuffle_ids(group, p, len(tiles)*ROWS)
                blocks.append((f"{group}_{p}.npy", all_features(tiles, ids)))
                if len(blocks) == 5:
                    save_batch(blocks, model, output)
                    blocks.clear()
            if blocks:
                save_batch(blocks, model, output)
            print("Scored", group, label, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("weights")
    cli.add_argument("output")
    args = cli.parse_args()
    extract(args.archive, args.weights, args.output)
