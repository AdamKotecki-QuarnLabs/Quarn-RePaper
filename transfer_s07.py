"""Additional independent virtual pairings from the D2 originals."""
from io import BytesIO
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from PIL import Image
from features_s04 import digest,ROOT
from run_s07 import SHAPE,N,shuffle,score,SEED
from assemble_s07 import components,edge_matrices,assemble
from control_s07 import accuracy


def split_pair(a,b):
    rows,cols = SHAPE
    h,w = np.minimum(a.shape,b.shape)//[rows,cols]
    def tiles(x):
        y0,x0 = (np.array(x.shape)-[rows*h,cols*w])//2
        return x[y0:y0+rows*h,x0:x0+cols*w].reshape(rows,h,cols,w).transpose(0,2,1,3)
    return np.stack([tiles(a),tiles(b)[:,::-1]],axis=2).reshape(2*N,h,w)


def trial(images,seed):
    x,inv = shuffle(images,seed)
    key = inv[np.arange(0,2*N,2).reshape(SHAPE)]
    report = dict(tile=list(x.shape[1:]))
    for tag in ("known","blind"):
        data = score(x,key,tag=="blind")
        report[tag] = {m:data["total"][m]["hits"] for m in ("front","back","both")}
    try:
        parts = components(edge_matrices(x))
        report["groups"] = len(parts)
        if len(parts)>12:
            raise ValueError("Too many components")
        winners,_,info = assemble(x,limit=200000)
        if len(winners)>1:
            raise ValueError("Tied")
        report["placement"] = accuracy(winners[0],key)
    except ValueError as exc:
        report["stop"] = str(exc)
    return report


def run(archive):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    rows = []
    with zipfile.ZipFile(archive) as z:
        def load(i):
            with Image.open(BytesIO(z.read(f"datasets/D2/integral/D{i:03}.TIF"))) as im:
                return np.array(im.convert("L"))
        for i in range(1,21,2):
            rows.append(dict(pair=[i,i+1],**trial(split_pair(load(i),load(i+1)),SEED+i)))
    totals = {}
    for tag in ("known","blind"):
        totals[tag] = {k:sum(r[tag][k] for r in rows) for k in ("front","back","both")}
        totals[tag]["wins_vs_better"] = sum(r[tag]["both"]>max(r[tag]["front"],r[tag]["back"]) for r in rows)
    return dict(pages=rows,total=totals,complete=sum(r.get("placement",{}).get("position")==N for r in rows))


if __name__=="__main__":
    print(json.dumps(run(sys.argv[1]),indent=2))
