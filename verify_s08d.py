"""Audit the cross-document example after filtering and export."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from assemble_s07 import mirror
from examples_s08c import examples, ROOT, digest
from group_s08c import contacts
from measure_s08 import measure, reference, visible
from export_s08d import export
from faces_s08d import previous, refine


def run(archive, dest):
    if digest(archive) != json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    _, x, grids = next(item for item in examples(archive) if item[0]=="cross")
    ref = json.loads((ROOT/"S08c/cross.json").read_text())
    source = ref["part"]
    picked, old, _ = previous(x)
    if sorted(map(tuple,source)) not in [sorted(map(tuple,p)) for p in picked]:
        raise ValueError("S08c group not reproduced")
    variants, votes = refine(x, old, picked)
    owner, truth, _ = reference(grids)
    tiles = {t//2 for r,c,t in source}
    original, new = visible(source) & contacts(old), visible(source)-contacts(old)
    if new-truth != set(map(tuple,ref["errors"])):
        raise ValueError("Different errors")
    result = dict(added=len(new), old=len(original), variants={})
    for name,out in variants.items():
        edges = contacts(out)
        sub = [p for p in out if any(t//2 in tiles for r,c,t in p)]
        result["variants"][name] = dict(sizes=list(map(len,sub)),correct=len(new & truth & edges),
                                        errors=len((new-truth)&edges))
    result["edges"] = [dict(edge=e, votes=votes[e], correct=e in truth,
                             kept=e in contacts(variants["both"])) for e in sorted(new)]
    dest = Path(dest)
    h,w = x.shape[1:]
    export(x.reshape(-1,2,h,w),dest)
    record = json.loads((dest/"audit.json").read_text())
    if record["pixel_sha256"] != [hashlib.sha256(a.tobytes()).hexdigest() for a in x]:
        raise ValueError("Source hashes differ")
    if contacts(record["parts"]) != contacts(variants["both"]):
        raise ValueError("Wrong export")
    stats = measure(record["parts"], grids)
    files = empty = printed = 0
    for k,p in enumerate(record["parts"]):
        if len(p)<4:
            continue
        for side,q in enumerate((p,mirror(p)),1):
            with Image.open(dest/f"group_{k:04}_side{side}.png") as im:
                a = np.array(im)
            loc = {(r,c):t for r,c,t in q}
            expected = (1+max(r for r,c in loc),1+max(c for r,c in loc))
            if a.shape != (expected[0]*h,expected[1]*w,2):
                raise ValueError("Dimensions")
            files += 1
            for r,c in np.ndindex(expected):
                b = a[r*h:(r+1)*h,c*w:(c+1)*w]
                if (r,c) in loc:
                    if not np.all(b[:,:,1]==255) or not np.array_equal(b[:,:,0],x[loc[r,c]]):
                        raise ValueError("Pixel mismatch")
                    printed += 1
                else:
                    if b.any():
                        raise ValueError("Lost transparency")
                    empty += 1
    result["export"] = dict(files=files,faces=printed,transparent=empty,**stats)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    run(*sys.argv[1:])
