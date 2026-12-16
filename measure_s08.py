"""Shared scoring. IDs in the answer key are local anonymous tile indices."""
import csv
import json
from pathlib import Path
import numpy as np
from rollback_s07b import canonical
from run_s07 import SEED

LEVELS = (0,10,20)


def included(n,source,pct):
    order = np.random.default_rng([SEED,8,source]).permutation(n)
    return order[round(n*pct/100):]


def reference(grids):
    """Grid values are anonymous front image indices, -1 denotes a removed tile."""
    owners,truth,gaps = {},set(),set()
    for doc,grid in enumerate(grids):
        for (r,c),t in np.ndenumerate(grid):
            if t>=0:
                if int(t)//2 in owners:
                    raise ValueError("Duplicate tile")
                owners[int(t)//2] = doc
            for axis,(dy,dx) in enumerate(((0,1),(1,0))):
                if r+dy>=len(grid) or c+dx>=grid.shape[1]:
                    continue
                i,j = int(t),int(grid[r+dy,c+dx])
                if i>=0 and j>=0:
                    truth.add(canonical(axis,i,j))
                elif i>=0 or j>=0:
                    gaps.add(ports((axis,i,j))[int(i<0)])
    return owners,truth,gaps


def ports(edge):
    axis,i,j = edge
    if axis==0:
        return (0,i),(0,j^1)
    return (1,i//2),(2,j//2)


def visible(part):
    values = {(r,c):int(t) for r,c,t in part}
    if len(values)!=len(part):
        raise ValueError("Overlap")
    return {canonical(axis,t,values[r+dy,c+dx])
            for (r,c),t in values.items()
            for axis,(dy,dx) in enumerate(((0,1),(1,0))) if (r+dy,c+dx) in values}


def measure(parts,grids):
    owner,truth,gaps = reference(grids)
    ids = sorted(t//2 for p in parts for r,c,t in p)
    if ids!=sorted(owner):
        raise ValueError("Not a partition")
    clean4 = complete = mixed = mixed_tiles = 0
    contacts = set()
    for part in parts:
        edges = visible(part)
        contacts.update(edges)
        docs = {owner[t//2] for r,c,t in part}
        if len(docs)>1:
            mixed += 1
            mixed_tiles += len(part)
        if len(docs)==1 and edges<=truth:
            clean4 += len(part) if len(part)>=4 else 0
            complete += int(len(part)==grids[next(iter(docs))].size)
    used = {port for e in contacts for port in ports(e)}
    if len(used)!=2*len(contacts):
        raise ValueError("Port collision")
    cross = sum(owner[i//2]!=owner[j//2] for axis,i,j in contacts)
    correct = len(contacts & truth)
    return dict(pages=len(grids),pieces=len(ids),available=len(truth),correct=correct,
                cross=cross,within=len(contacts)-cross-correct,gaps=len(gaps),
                refused=len(gaps-used),groups=len(parts),mixed=mixed,mixed_tiles=mixed_tiles,
                clean4=clean4,complete=complete)


def save(dest,tag,rows):
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/(tag+".csv")).open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    totals = {}
    for row in rows:
        key = "/".join(str(row[k]) for k in ("data","pool","pct","method"))
        acc = totals.setdefault(key,{})
        for k,v in row.items():
            if k not in ("data","pool","pct","method","batch"):
                acc[k] = acc.get(k,0)+int(v)
    (dest/(tag+".json")).write_text(json.dumps(totals,indent=2,sort_keys=True)+"\n")
