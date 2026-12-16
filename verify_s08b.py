"""Check S08b exports for the fifteen D3 validation mixtures against the input pixels."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from assemble_s07 import mirror
from export_s08b import export
from measure_s08 import measure
from run_s08b import sample as generate,ROOT,digest


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    rows = list(csv.DictReader((ROOT/"S08b/test.csv").open()))
    reports = []
    for first in range(41,101,4):
        name,sample,grids = generate(archive,"D3",first)
        folder = Path(dest)/name
        h,w = sample.shape[1:]
        export(sample.reshape(-1,2,h,w),folder)
        parts = json.loads((folder/"audit.json").read_text())["parts"]
        stats = measure(parts,grids)
        expected = next(r for r in rows if r["method"]=="w1" and r["batch"]==name and r["data"]=="D3")
        if any(v!=int(expected[k]) for k,v in stats.items()):
            raise ValueError("Export does not match test measurements")
        printed = empty = files = 0
        for k,p in enumerate(parts):
            if len(p)<4:
                continue
            for side,q in enumerate((p,mirror(p)),1):
                with Image.open(folder/f"group_{k:04}_side{side}.png") as im:
                    a = np.array(im)
                refs = {(r,c):t for r,c,t in q}
                expected = ((1+max(r for r,c in refs))*h,(1+max(c for r,c in refs))*w,2)
                if a.shape!=expected:
                    raise ValueError("Invalid group dimensions")
                files += 1
                for r in range(a.shape[0]//h):
                    for c in range(a.shape[1]//w):
                        b = a[r*h:(r+1)*h,c*w:(c+1)*w]
                        if (r,c) in refs:
                            if not np.all(b[:,:,1]==255) or not np.array_equal(b[:,:,0],sample[refs[r,c]]):
                                raise ValueError("Pixel mismatch")
                            printed += 1
                        else:
                            if b.any():
                                raise ValueError("Filled empty slot")
                            empty += 1
        reports.append(dict(batch=name,files=files,printed_faces=printed,transparent_cells=empty,**stats))
    print(json.dumps(reports,indent=2))


if __name__=="__main__":
    run(*sys.argv[1:])
