"""Compare the exported queue and source images with the known D2 reconstruction."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from assemble_s07 import mirror
from duplex_s08 import picture
from examples_s08c import examples, digest, ROOT
from export_s08e import export, marker


def run(archive,raw,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Unexpected archive")
    _,x,_ = next(r for r in examples(archive) if r[0]=="cross")
    dest = Path(dest)
    export(x.reshape(-1,2,*x.shape[1:]),dest)
    parts = json.loads((dest/"audit.json").read_text())["parts"]
    queue = json.loads((dest/"queue.json").read_text())
    with (Path(raw)/"queues.csv").open() as f:
        ref = [r for r in csv.DictReader(f) if (r["data"],r["rep"],r["pool"],r["first"])==("D2","1","5","1")]
    if len(queue)!=len(ref) or not ref:
        raise ValueError("Incomplete queue")
    pixels = files = 0
    for row,r in zip(queue,sorted(ref,key=lambda q:int(q["combined_rank"]))):
        k = row["index"]
        if k!=int(r["index"]) or row["combined"]!=float(r["combined"]):
            raise ValueError("Rank changed")
        p = parts[k]
        for side,view in enumerate((p,mirror(p)),1):
            marker(view,row["witness"])
            with Image.open(dest/f"group_{k:04}_side{side}.png") as im:
                a = np.array(im)
            if not np.array_equal(a,picture(x,view)):
                raise ValueError("Source altered")
            pixels += a.shape[0]*a.shape[1]
            files += 1
    print(json.dumps(dict(groups=len(queue),images=files,pixels=pixels,
                          first_index=queue[0]["index"],edge=queue[0]["witness"]),indent=2))


if __name__=="__main__":
    run(*sys.argv[1:])
