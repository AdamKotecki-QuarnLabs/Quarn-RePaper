"""Audit S01c crops or regenerate them from the original DARPA sheet."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
import zipfile

import numpy as np
from PIL import Image
from check_s01c import split_sheet


def span(mask):
    """Extent along the first principal axis of the segmented area, in pixels."""
    y, x = np.where(mask)
    xy = np.column_stack((x, y)).astype(float)
    xy -= xy.mean(axis=0)
    axis = np.linalg.eigh(xy.T @ xy)[1][:, -1]
    return float(np.ptp(xy @ axis) + 1)


def audit(source):
    ref = json.loads((Path(__file__).parent / "docs/S01c/results.json").read_text())["darpa"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        if zipfile.is_zipfile(source):
            with zipfile.ZipFile(source) as z:
                if z.testzip():
                    raise ValueError("Bad CRC")
                data = z.read("Puzzle1_400dpi.png")
                table = z.read("regions.csv")
                files = {f:z.read(f) for f in z.namelist() if f.startswith("regions/") and f.endswith(".png")}
        else:
            data = Path(source).read_bytes()
            split_sheet(source, tmp)
            table = (tmp / "regions.csv").read_bytes()
            files = {"regions/"+p.name:p.read_bytes() for p in (tmp / "regions").glob("*.png")}
        if hashlib.sha256(data).hexdigest() != ref["sha256"]:
            raise ValueError("Wrong DARPA sheet")
        im = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
        occupied = np.zeros(im.shape[:2], dtype=bool)
        lengths, review = [], []
        for r in csv.DictReader(io.StringIO(table.decode())):
            x, y, w, h = (int(r[k]) for k in ("x", "y", "w", "h"))
            crop = np.asarray(Image.open(io.BytesIO(files.pop("regions/"+r["file"]))))
            if not np.array_equal(crop[..., :3], im[y:y+h, x:x+w]):
                raise ValueError("Pixel mismatch")
            mask = crop[..., 3] > 0
            area = occupied[y:y+h, x:x+w]
            if np.any(area & mask) or mask.sum() != int(r["pixels"]):
                raise ValueError("Mask mismatch")
            area |= mask
            if int(r["review"]):
                review.append(r["file"])
            else:
                lengths.append(span(mask)*25.4/400)
        if files or len(review) != ref["review"] or len(lengths)+len(review) != ref["regions"]:
            raise ValueError("Wrong regional coverage")
        return dict(regions=ref["regions"], excluded=review, measured=len(lengths),
                    mm_p10_p50_p90=np.percentile(lengths, [10, 50, 90]).round(3).tolist(),
                    pixels=int(occupied.sum()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source")
    print(json.dumps(audit(cli.parse_args().source), indent=2))
