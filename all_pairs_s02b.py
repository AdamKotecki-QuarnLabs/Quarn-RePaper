"""Exploratory: average over all pairings and delete-one-page sensitivity."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import zipfile
import numpy as np
from run_s02b import digest, load_masks
from stress_s02b import other_pair


def aggregate(values):
    n = len(values)
    if n < 4 or values.shape != (n, n) or not np.allclose(values.T, values) or np.any(values.diagonal()):
        raise ValueError("Expected symmetric scores with a zero diagonal")
    mean = values.sum() / (n * (n - 1))
    leave_out = (values.sum() - 2*values.sum(axis=1)) / ((n-1)*(n-2))
    se = np.sqrt((n-1)/n * np.sum((leave_out - leave_out.mean())**2))
    return dict(pages=n, pairs=n*(n-1)//2, mean=float(mean), jackknife_se=float(se),
                low=float(mean-1.96*se), high=float(mean+1.96*se),
                min_delete_one=float(leave_out.min()), max_delete_one=float(leave_out.max()))


def run(archive, group):
    ref = json.loads((Path(__file__).parent / "docs/S01c/results.json").read_text())
    if digest(archive) != ref["sha256"]:
        raise ValueError("Wrong archive")
    paths = {}
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
                paths.setdefault(name.split("/")[3], []).append(name)
        pages = [load_masks(z, v) for v in paths.values()]
    matrix = np.zeros((len(pages), len(pages)))
    for i, j in combinations(range(len(pages)), 2):
        a, b = pages[i], pages[j]
        matrix[i, j] = matrix[j, i] = (other_pair(a, b) + other_pair(b, a))/2
    return dict(group=group, **aggregate(matrix))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    args = cli.parse_args()
    print(json.dumps([run(args.archive, group) for group in ("D2", "D3")], indent=2))
