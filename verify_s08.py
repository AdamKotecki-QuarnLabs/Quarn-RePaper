"""Verify every visible source tile and blank gap in all five D2 mixed exports."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from assemble_s07 import mirror
from duplex_s08 import export
from measure_s08 import measure
from run_s08 import cases,experiment


def run(archive,dest):
    reports = []
    for names,x,keys in cases(archive):
        order,grids = experiment(names,x,keys,10,[0,1])
        sample = x[order]
        name = "+".join(names)
        folder = Path(dest)/name
        h,w = x.shape[1:]
        export(sample.reshape(-1,2,h,w),folder)
        parts = json.loads((folder/"audit.json").read_text())["parts"]
        stats = measure(parts,grids)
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
