"""Audit only mechanical strips. Also split the DARPA Puzzle 1 sheet, if supplied."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

import numpy as np
from PIL import Image


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def audit(source, dest):
    result = {}
    with zipfile.ZipFile(source) as z, (dest / "strips.csv").open("w", newline="") as out:
        bad = z.testzip()
        if bad:
            raise ValueError(f"Bad CRC: {bad}")
        names = set(z.namelist())
        writer = csv.writer(out)
        writer.writerow(["dataset", "page", "source_index", "width", "height", "image", "mask"])
        for group in ("D1", "D2", "D3"):
            prefix = f"datasets/{group}/mechanical/"
            seen, masks, unusual = set(), set(), []
            for name in sorted(names):
                if not name.startswith(prefix) or "/strips/" not in name or name.endswith("/"):
                    continue
                page, _, filename = name[len(prefix):].split("/")
                match = re.fullmatch(page + r"(\d\d)(\]?)\.jpe?g", filename)
                if not match:
                    raise ValueError(name)
                index = int(match[1])
                if match[2]:
                    unusual.append(filename)
                if (page, index) in seen:
                    raise ValueError(f"Duplicate: {name}")
                seen.add((page, index))
                with Image.open(io.BytesIO(z.read(name))) as im:
                    im.load()
                    w, h = im.size
                mask = ""
                if group != "D1":
                    mask = f"{prefix}{page}/masks/{Path(filename).stem}.npy"
                    a = np.load(io.BytesIO(z.read(mask)), allow_pickle=False)
                    if a.shape != (h, w) or a.dtype != np.uint8 or not a.any() or ((a != 0) & (a != 255)).any():
                        raise ValueError(f"Invalid mask: {mask}")
                    masks.add(mask)
                writer.writerow([group, page, index, w, h, name, mask])
            if not seen or masks != {p for p in names if p.startswith(prefix) and p.endswith(".npy") and "/masks/" in p}:
                raise ValueError(group)
            pages = {p for p, _ in seen}
            missing = sum(max(i for q, i in seen if q == p) - min(i for q, i in seen if q == p) + 1 for p in pages) - len(seen)
            result[group] = dict(pages=len(pages), strips=len(seen), masks=len(masks),
                                 unusual=unusual, internal_index_gaps=missing)
    return {"sha256": digest(source), "groups": result}


def split_sheet(source, dest):
    """Specific to the magenta sheet and white title of DARPA Puzzle 1."""
    from scipy import ndimage as ndi

    im = Image.open(source).convert("RGB")
    if im.size != (4676, 3609):
        raise ValueError("Expected the complete DARPA Puzzle 1 image at 400 dpi")
    _, g, b = np.asarray(im).astype(np.int16).transpose(2, 0, 1)
    fg = ndi.binary_closing((g > b - 20) | (g > 95))
    regions, _ = ndi.label(ndi.binary_fill_holes(ndi.binary_opening(fg, iterations=2)))
    folder = dest / "regions"
    folder.mkdir(exist_ok=True)
    total = flagged = title = 0
    with (dest / "regions.csv").open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["file", "x", "y", "w", "h", "pixels", "review"])
        for i, (ys, xs) in enumerate(ndi.find_objects(regions), 1):
            alpha = regions[ys, xs] == i
            area = int(alpha.sum())
            if area < 400:
                continue
            if xs.stop < 1400 and ys.stop < 500 and area > 300000:
                title += 1
                continue
            total += 1
            name = f"R{total:03d}.png"
            crop = im.crop((xs.start, ys.start, xs.stop, ys.stop))
            crop.putalpha(Image.fromarray(alpha.astype(np.uint8) * 255))
            crop.save(folder / name, dpi=(400, 400))
            review = area > 40000 or crop.width > 330 or crop.height > 535
            flagged += int(review)
            writer.writerow([name, xs.start, ys.start, *crop.size, area, int(review)])
    if title != 1:
        raise ValueError("Title region not detected")
    return dict(sha256=digest(source), regions=total, review=flagged, title=title)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--darpa", type=Path)
    args = cli.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    stats = audit(args.archive, args.destination)
    if args.darpa:
        stats["darpa"] = split_sheet(args.darpa, args.destination)
    (args.destination / "results.json").write_text(json.dumps(stats, indent=2) + "\n")
