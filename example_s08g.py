"""Post-hoc forensic check of the remaining synthetic same-template failure."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image
from run_s08g import load,mix,partition,reference,measure,read
from guard_s08g import reconstruct
from assemble_s07 import mirror
from duplex_s08 import picture
from trace_s08f import cost
from measure_s08 import visible
from ambiguity_s08f import lookup


def run(folder):
    folder=Path(folder)
    row,=[r for r in read(folder/"pools.csv") if r["data"]=="forms_new" and r["method"]=="both"
          and int(r["cross"])>0]
    x,keys=load(None,"forms_new",1)
    order,grids=mix(keys,401,int(row["rep"]))
    start,idx,gs=next(z for z in partition(grids,5) if z[0]==int(row["start"]))
    pool=x[order[idx]]
    out,_,_=reconstruct(pool)
    if any(str(v)!=row[k] for k,v in measure(out,gs).items()):
        raise ValueError("Reproduction failed")
    owner,truth,_=reference(gs)
    group,=[p for p in out if len({owner[t//2] for y,c,t in p})>1]
    loc=lookup(gs,np.arange(start+1,start+6))
    main=max(range(5),key=lambda d:sum(owner[t//2]==d for y,c,t in group))
    if any(t not in gs[owner[t//2]] for y,c,t in group):
        group=mirror(group)
    record=[]
    reference_group=[]
    for y,c,t in group:
        doc,r,col=loc[t//2]
        if gs[doc-start-1][r,col]!=t:
            raise ValueError("Unexpected orientation")
        proper=keys[start+main][r,col]
        reference_group.append((y,c,int(proper)))
        record.append(dict(y=y,x=c,sheet=doc,row=r,col=col,
                           present=bool(gs[main][r,col]>=0),source=int(order[idx[t]]),
                           expected=int(proper)))
    if len({(d["row"]-d["y"],d["col"]-d["x"]) for d in record})!=1:
        raise ValueError("Not a common layout")
    for label,images,p in [("actual",pool,group),("source",x,reference_group)]:
        for i,q in enumerate([p,mirror(p)]):
            Image.fromarray(picture(images,q)).save(folder/f"{label}_{i}.png")
    tile,=[r for r in record if r["sheet"]!=start+1+main]
    details=[]
    for e in sorted(visible(group)-truth):
        a,b,c=e
        j,k=int(order[idx[b]]),int(order[idx[c]])
        def swap(t):
            return tile["expected"]^(t%2) if t//2==tile["source"]//2 else t
        details.append(dict(axis=a,actual=cost(x,(a,j,k)),expected=cost(x,(a,swap(j),swap(k)))))
    (folder/"example.json").write_text(json.dumps(dict(rep=int(row["rep"]),tiles=record,
         costs=details),indent=2)+"\n")


if __name__=="__main__":
    run(sys.argv[1])
