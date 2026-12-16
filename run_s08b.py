"""Reproduce the exact S08 mixture inputs and verify all baseline metrics per batch."""
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from PIL import Image
from features_s04 import ROOT,digest
from run_s07 import N,SEED,SHAPE,shuffle
from transfer_s07 import split_pair
from run_s08 import experiment
from measure_s08 import measure,save,visible,reference
from context_s08b import variants


def sample(archive,data,first,pct=10):
    with zipfile.ZipFile(archive) as z:
        lookup = json.loads(z.read("datasets/D3/mechanical/doc2image.json"))
        def page(i):
            path = ("datasets/"+lookup[f"D{i:03}"] if data=="D3" else
                    f"datasets/D2/integral/D{i:03}.TIF")
            with Image.open(z.open(path)) as im:
                if data=="D3":
                    if im.mode!="1":
                        raise ValueError("Expected binary original")
                    im = im.resize((1710,2200),Image.Resampling.NEAREST)
                return np.array(im.convert("L"))
        names,keys,images = [],[],[]
        for i in [first,first+2]:
            names.append(f"{i:02}-{i+1:02}")
            x,inv = shuffle(split_pair(page(i),page(i+1)),SEED+i)
            keys.append(inv[np.arange(0,2*N,2).reshape(SHAPE)]+2*N*len(images))
            images.append(x)
    x = np.concatenate(images)
    order,grids = experiment(names,x,keys,pct,[0,1])
    return "+".join(names),x[order],grids


def baseline(data,name,pct):
    filename = "binary.csv" if data=="D3" else "duplex.csv"
    with (ROOT/"S08"/filename).open() as f:
        return next(r for r in csv.DictReader(f) if r["batch"]==name and
                    r["method"]=="cycle" and int(r["pct"])==pct and r["pool"]=="mixed")


def trial(args):
    archive,data,first,pct = args
    name,x,grids = sample(archive,data,first,pct)
    truth = reference(grids)[1]
    expected = baseline(data,name,pct)
    rows = []
    for method,parts,links in variants(x):
        stats = measure(parts,grids)
        edges = set().union(*(visible(p) for p in parts))
        if method=="s08":
            original = edges
            if any(int(expected[k])!=v for k,v in stats.items()):
                raise ValueError("S08 mismatch "+name)
        if not original<=edges:
            raise ValueError("Original contact lost")
        rows.append(dict(data=data,pool="mixed",batch=name,pct=pct,method=method,
                         **stats,new_ok=len((edges-original)&truth),
                         new_wrong=len((edges-original)-truth)))
    return rows


def run(archive,dest,stage):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    jobs = {"dev":[("D3",i,10) for i in range(1,41,4)],
            "test":[("D3",i,10) for i in range(41,101,4)]+[("D2",i,10) for i in range(1,21,4)],
            "complete":[(a,i,0) for a,n in [("D3",100),("D2",20)] for i in range(1,n+1,4)]}
    if stage!="dev" and not (ROOT/"S08b/selection.md").is_file():
        raise ValueError("Record the development choice first")
    with ProcessPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(trial,[(archive,*j) for j in jobs[stage]]) for r in batch]
    save(dest,stage,rows)


if __name__=="__main__":
    run(*sys.argv[1:])
