"""Exploratory paired ablation: ink vs shape plus ink at the same lag."""
import argparse
import io
import json
from pathlib import Path
import zipfile
from run_s03 import (SEED, MM, STEP, MODES, CAL, offsets, crop, layout, normal,
                     evaluate, summarize, compare, digest)
from run_s02 import profiles
from PIL import Image
import numpy as np


def joint(query, candidates):
    a = [normal(query[..., i]) for i in range(2)]
    b = [normal(candidates[..., i]) for i in range(2)]

    def at(i, j):
        return .5 * (a[0][:, i] @ b[0][:, j].T + a[1][:, i] @ b[1][:, j].T)

    out = at(slice(None), slice(None))
    for lag in range(1, min(6, query.shape[1]//5)+1):
        for i, j in [(slice(lag, None), slice(-lag)), (slice(-lag), slice(lag, None))]:
            np.maximum(out, at(i, j), out=out)
    return out


def describe(rows, ids):
    report = summarize(rows, ids)
    return {k:report[k] for k in ("hits", "top1_pct", "ci95", "top5_pct", "all_top1", "k95_pool")}


def load(z, keys, group):
    f = []
    for key in keys:
        mask = np.load(io.BytesIO(z.read(key)), allow_pickle=False)
        photo = key.replace("/masks/", "/strips/")[:-4] + (".jpeg" if group == "D2" else ".jpg")
        with Image.open(io.BytesIO(z.read(photo))) as im:
            f.append(profiles(mask, np.asarray(im.convert("L"))))
    size = min(a.shape[-1] for a in f)
    x = np.stack([a[..., :size] for a in f])
    origin = offsets(x[:, :, 0, :CAL])
    return [crop(x[:, :, i], True, origin) for i in range(2)]


def run(archive, group):
    root = Path(__file__).parent / "docs"
    reference = json.loads((root / "S01c/results.json").read_text())
    if digest(archive) != reference["sha256"]:
        raise ValueError("Wrong archive")
    base = json.loads((root / f"S03/{group}.json").read_text())["results"]
    paths, data = {}, {}
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if name.startswith(f"datasets/{group}/mechanical/") and "/masks/" in name and name.endswith(".npy"):
                paths.setdefault(name.split("/")[3], []).append(name)
        for page, keys in paths.items():
            shape, ink = load(z, keys, group)
            for mm in MM:
                size = 2*round(mm/STEP/2)
                for mode in MODES:
                    edges, q, t = layout(shape, size, mode)
                    gray = layout(ink, size, mode)[0]
                    choices = [("shape", edges, compare), ("ink", gray, compare),
                               ("joint", np.stack([edges, gray], axis=-1), joint)]
                    for name, tiles, func in choices:
                        rng = np.random.default_rng([SEED, int(group[1:]), int(page[1:]), mm])
                        ranks = evaluate(tiles, q, t, rng, metric=func)["full"]
                        data.setdefault(f"{mode}-{mm}-{name}", []).append(
                            (len(shape)*edges.shape[2]-1, ranks))
    ids = np.random.default_rng(SEED).integers(len(paths), size=(5000, len(paths)))
    out = {}
    for key, rows in data.items():
        name, metric = key.rsplit("-", 1)
        result = describe(rows, ids)
        if metric == "shape":
            if any(base[name+"-full"][k] != v for k,v in result.items()):
                raise ValueError("Failed to replicate mask-only scores")
            continue
        if metric == "joint":
            paired = data[name+"-shape"]
            delta = np.array([int((y == 1).sum())-int((x == 1).sum())
                              for (_, x), (_, y) in zip(paired, rows)])
            n = np.array([v.size for _, v in rows])
            result["delta_shape_pp"] = float(100*delta.sum()/n.sum())
            result["delta_ci95"] = np.quantile(100*delta[ids].sum(axis=1)/n[ids].sum(axis=1),
                                              [.025, .975]).round(4).tolist()
        out[key] = result
    return dict(group=group, pages=len(paths), results=out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive")
    cli.add_argument("group", choices=["D2", "D3"])
    args = cli.parse_args()
    print(json.dumps(run(args.archive, args.group), indent=2))
