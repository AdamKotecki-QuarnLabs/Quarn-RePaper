"""Reproduce the failed D3 proposal and the cross-document D2 counterexample."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from pool_s08c import mix,partition
from run_s07 import N
from run_s08c import sample,SEED,damage,ROOT,digest
from measure_s08 import visible,reference
from context_s08b import edge_matrices,scores
from group_s08c import prepare,features,contacts,seam
from duplex_s08 import picture
from decide_s08c import reasons


def examples(archive):
    _,x,g = sample(archive,"D3",41,0)
    order,keys = damage(g,14,np.random.default_rng([SEED,81,41,14]))
    yield "proposal",x[order],keys
    pages,grids = [],[]
    for i in range(1,21,4):
        _,x,g = sample(archive,"D2",i,0)
        grids.extend([a+len(pages)*4*N for a in g])
        pages.append(x)
    order,keys = mix(grids,1,1)
    _,idx,gg = next(partition(keys,5))
    yield "cross",np.concatenate(pages)[order[idx]],gg


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    for name,x,keys in examples(archive):
        d = [next(scores(x,a,(1,))) for a in range(2)]
        old,_,full,links,raw,_ = prepare(edge_matrices(x),d)
        owner,truth,_ = reference(keys)
        failures = [(k,ids,new,stats) for k,ids,new,stats in features(x,old,full,links,raw,d)
                    if set(new)-truth]
        if len(failures)!=1:
            raise ValueError("Wrong number of failing groups")
        k,ids,new,stats = failures[0]
        part = full[k]
        defects = sorted(set(new)-truth)
        report = dict(part=part,errors=defects,original=sorted(contacts(old)&visible(part)),
                      by_page=[owner[t//2] for r,c,t in part],reasons=reasons(stats),
                      base_sizes=[len(old[i]) for i in ids],stats=stats,
                      evidence=[dict(edge=e,explicit=e in links,
                                dice=round(float(1-d[e[0]][e[1],e[2]]),6),
                                jump=round(float(seam(x,e)[0]),6)) for e in defects])
        Image.fromarray(picture(x,part)).save(dest/(name+".png"))
        (dest/(name+".json")).write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    run(*sys.argv[1:])
