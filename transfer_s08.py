"""Additional transfer to binary CDIP rasters. Front and back are synthetic."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import csv
import json
import sys
import zipfile
import numpy as np
from PIL import Image
from features_s04 import ROOT,digest
from run_s07 import N,SEED,SHAPE,shuffle
from transfer_s07 import split_pair
from control_s07 import accuracy
from reconstruct_s07b import reconstruct
from run_s08 import experiment,layouts,edge_matrices,measure,save


def trial(args):
    archive,first = args
    with zipfile.ZipFile(archive) as z:
        lookup = json.loads(z.read("datasets/D3/mechanical/doc2image.json"))
        def page(i):
            name = "datasets/"+lookup[f"D{i:03}"]
            with Image.open(z.open(name)) as im:
                if im.mode!="1":
                    raise ValueError("Expected binary source")
                return np.array(im.resize((1710,2200),Image.Resampling.NEAREST).convert("L"))
        names,keys,images,full,rows = [],[],[],[],[]
        for i in [first,first+2]:
            name = f"{i:02}-{i+1:02}"
            x,inv = shuffle(split_pair(page(i),page(i+1)),SEED+i)
            key = inv[np.arange(0,2*N,2).reshape(SHAPE)]
            g,audit = reconstruct(x.reshape(N,2,*x.shape[-2:]))
            hit = accuracy(g,key)["position"] if g is not None else None
            full.append(dict(pair=name,status=audit["status"],positions=hit))
            names.append(name)
            keys.append(key+2*N*len(images))
            images.append(x)
    x = np.concatenate(images)
    scores = edge_matrices(x)
    for pct in (0,10):
        for batch in ([0],[1],[0,1]):
            order,grids = experiment(names,x,keys,pct,batch)
            raw,parts,_ = layouts([m[np.ix_(order,order)] for m in scores])
            for method,groups in (("ranked",raw),("cycle",parts)):
                rows.append(dict(data="D3",pool="solo" if len(batch)==1 else "mixed",
                        batch="+".join(names[i] for i in batch),pct=pct,
                        method=method,**measure(groups,grids)))
    return full,rows


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    rows,full = [],[]
    with ProcessPoolExecutor(3) as pool:
        for a,b in pool.map(trial,[(archive,i) for i in range(1,101,4)]):
            full.extend(a)
            rows.extend(b)
    save(dest,"binary",rows)
    with (Path(dest)/"full.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=full[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(full)


if __name__=="__main__":
    run(*sys.argv[1:])
