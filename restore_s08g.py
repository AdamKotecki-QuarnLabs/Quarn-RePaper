"""Intervene on presence of the two competing tiles only, then rerun blindly."""
from pathlib import Path
import json
import sys
import numpy as np
from run_s08g import load,mix,partition,reference,measure,read,save
from guard_s08g import reconstruct,contacts


def run(folder):
    folder=Path(folder)
    info=json.loads((folder/"example.json").read_text())
    tile,=[r for r in info["tiles"] if not r["present"]]
    own,other=tile["expected"],tile["source"]
    peers={r["source"]//2 for r in info["tiles"] if
           abs(r["x"]-tile["x"])+abs(r["y"]-tile["y"])==1}
    x,keys=load(None,"forms_new",1)
    order,grids=mix(keys,401,info["rep"])
    start,idx,_=next(z for z in partition(grids,5) if z[0]<=tile["sheet"]-1<z[0]+5)
    base=order[idx]
    if own in base or other not in base or len(peers)!=2:
        raise ValueError("Unexpected baseline")
    rows=[]
    for restore in (False,True):
        for keep in (True,False):
            ids=base if keep else base[base//2!=other//2]
            if restore:
                ids=np.r_[ids,own,own^1]
            out,_,_=reconstruct(x[ids])
            lookup=np.full(len(x),-1)
            lookup[ids]=np.arange(len(ids))
            gs=[lookup[g] for g in keys[start:start+5]]
            stats=measure(out,gs)
            pairs={frozenset([int(ids[i])//2,int(ids[j])//2]) for _,i,j in contacts(out)}
            def count(t):
                return sum(frozenset([t//2,p]) in pairs for p in peers)
            rows.append(dict(original=int(restore),foreign=int(keep),
                             own_links=count(own),foreign_links=count(other),**stats))
    ref,=[r for r in read(folder/"pools.csv") if r["data"]=="forms_new" and r["method"]=="both"
          and int(r["cross"])>0]
    if any(str(rows[0][k])!=ref[k] for k in stats) or rows[0]["foreign_links"]!=2:
        raise ValueError("Failed to reproduce")
    save(folder/"restoration.csv",rows)


if __name__=="__main__":
    run(sys.argv[1])
