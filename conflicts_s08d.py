"""Diagnose mixed groups in the supplementary runs without publishing scans."""
import json
import sys
import numpy as np
from run_s08d import N, sample, mix, partition, reference, previous, refine, ROOT, digest
from measure_s08 import visible
from faces_s08d import reverse, votes
from context_s08b import bands


def diagnose(archive, data, first, rep, size, offset, mode):
    pages, keys = [], []
    for i in range(first, first+20, 4):
        _, x, gs = sample(archive, data, i, 0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    order, grids = mix(keys, first, rep)
    _, idx, gs = next(row for row in partition(grids,size) if row[0]==offset)
    x = np.concatenate(pages)[order[idx]]
    picked, old, _ = previous(x)
    parts = old if mode=="s08" else refine(x,old,picked,(mode,))[0][mode]
    owners, truth, _ = reference(gs)
    mixed = [p for p in parts if len({owners[t//2] for r,c,t in p})>1]
    if len(mixed)!=1:
        raise ValueError("Expected one mixed group")
    p = mixed[0]
    errors = sorted(visible(p)-truth)
    info = votes(x,errors+[reverse(e) for e in errors])
    def details(e):
        a,i,j = e
        left,right = bands(x,a,1)
        return dict(edge=e,vote=info[e],length=len(left[i]),
                    ink=[int((v>0).sum()) for v in (left[i],right[j])])
    return dict(data=data,first=first+2*offset,rep=rep,pool=size,method=mode,
                tiles=[(r,c,t,owners[t//2]) for r,c,t in p],
                conflicts=[[details(e),details(reverse(e))] for e in errors])


if __name__=="__main__":
    path = sys.argv[1]
    if digest(path)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    print(json.dumps([diagnose(path,"D3",81,10,2,8,"either"),
                      diagnose(path,"D2",1,11,5,5,"s08")],indent=2))
