"""Audit all 190 unordered pairs. Scan recycling prevents population claims."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import csv
from io import BytesIO
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from PIL import Image
from features_s04 import digest,ROOT
from run_s07 import shuffle,SEED,N,SHAPE,load_images,read_key
from transfer_s07 import split_pair
from control_s07b import decisions
from assemble_s07 import edge_matrices
from run_s07b import solution
from veto_s07b import min_change,white_frame
from blocks_s07b import block_change


def audit(x,key):
    primary,extra = decisions(x)
    costs = edge_matrices(x)
    frame = white_frame(x)
    row = {}
    block_cache = {}
    for tag,(_,g,status) in (("primary",primary),("extra",extra)):
        change = min_change(g,costs,frame) if g is not None else None
        if change is not None and change>0 and id(g) not in block_cache:
            block_cache[id(g)] = block_change(g,x)
        row[tag+"_block_delta"] = block_cache.get(id(g))
        result = solution(g,status,key)
        row[tag] = result["status"]
        row[tag+"_positions"] = result["positions"]
        row[tag+"_delta"] = change
    return row


def block(task):
    archive,i = task
    out = []
    with zipfile.ZipFile(archive) as z:
        def load(t):
            with Image.open(BytesIO(z.read(f"datasets/D2/integral/D{t:03}.TIF"))) as im:
                return np.array(im.convert("L"))
        a = load(i)
        for j in range(1,21):
            if (i%2==1 and j%2==0):
                group = "original" if j==i+1 else "remixed"
            elif j>i and i%2==j%2:
                group = "same_parity"
            else:
                continue
            x,inv = shuffle(split_pair(a,load(j)),SEED+i)
            key = inv[np.arange(0,2*N,2).reshape(SHAPE)]
            out.append(dict(pair=f"{i:02}-{j:02}",group=group,**audit(x,key)))
    print("scan",i,flush=True)
    return out


def counts(rows,tag):
    a = Counter()
    for r in rows:
        status = r[tag]
        if status not in ("perfect","wrong"):
            a["initial_refusals"] += 1
        else:
            a[("retained_" if r[tag+"_delta"]>0 else "vetoed_")+status] += 1
    return {k:a[k] for k in ("retained_perfect","retained_wrong","vetoed_perfect","vetoed_wrong","initial_refusals")}


def blocks(rows,tag):
    a = Counter()
    for r in rows:
        delta = r[tag+"_block_delta"]
        if delta is not None:
            a[("retained_" if delta>0 else "vetoed_")+r[tag]] += 1
    return {k:a[k] for k in ("retained_perfect","retained_wrong","vetoed_perfect","vetoed_wrong")}


def run(archive,folder,paper,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    with ProcessPoolExecutor(5) as pool:
        rows = sum(pool.map(block,[(archive,i) for i in range(1,21)]),[])
    if len(rows)!=190 or len({tuple(sorted(r["pair"].split("-"))) for r in rows})!=190:
        raise ValueError("Incomplete or repeated pairs")
    ref = {r["pair"]:r for r in csv.DictReader((ROOT/"S07b/pairings.csv").read_text().splitlines())}
    result,diagnostic = {},{}
    for r in rows:
        for tag in ("primary","extra"):
            if r["pair"] in ref and ref[r["pair"]][tag+"_status"]!=r[tag]:
                raise ValueError("Prior comparison mismatch")
    for group in ("original","remixed","same_parity","all"):
        subset = [r for r in rows if r["group"]==group or group=="all"]
        diagnostic[group] = {tag:blocks(subset,tag) for tag in ("primary","extra")}
        result[group] = {tag:counts(subset,tag) for tag in ("primary","extra")}
    x,inv = shuffle(load_images(folder))
    result["cumcm"] = audit(x,inv[read_key(folder,paper)])
    diagnostic["cumcm"] = {k:result["cumcm"].pop(k) for k in ("primary_block_delta","extra_block_delta")}
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/"blocks.csv").open("w") as f:
        writer = csv.DictWriter(f,fieldnames=["pair","primary_block_delta","extra_block_delta"],lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(pair=row["pair"],primary_block_delta=row.pop("primary_block_delta"),
                                 extra_block_delta=row.pop("extra_block_delta")))
    (dest/"blocks.json").write_text(json.dumps(diagnostic,indent=2)+"\n")
    with (dest/"stability.csv").open("w") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (dest/"stability.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
