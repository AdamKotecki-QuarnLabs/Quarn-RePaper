"""Reproduce the DeepRec blank-strip rule on the three physical datasets."""
import io
import json
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np


def count(archive):
    result = {}
    cv2.setNumThreads(1)
    with zipfile.ZipFile(archive) as z:
        names = set(z.namelist())
        for group in ("D1", "D2", "D3"):
            total = blank = 0
            for key in sorted(names):
                if not key.startswith(f"datasets/{group}/mechanical/") or "/strips/" not in key or key.endswith("/"):
                    continue
                image = cv2.imdecode(np.frombuffer(z.read(key), np.uint8), cv2.IMREAD_COLOR)
                if group != "D1":
                    mask = str(Path(key).parent.parent / "masks" / (Path(key).stem + ".npy"))
                    image[np.load(io.BytesIO(z.read(mask)), allow_pickle=False) == 0] = 255
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                blank += int(cv2.GaussianBlur(gray, (5, 5), 0).min() >= 127)
                total += 1
            if not total:
                raise ValueError(group)
            result[group] = dict(raw=total, blank=blank, kept=total-blank)
    return dict(opencv=cv2.__version__, groups=result)


if __name__ == "__main__":
    print(json.dumps(count(sys.argv[1]), indent=2))
