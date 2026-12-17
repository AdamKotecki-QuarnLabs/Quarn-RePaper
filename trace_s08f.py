"""For observed false contacts only, check the fate and original S08 costs of true neighbours."""
import json
from pathlib import Path
import sys
import numpy as np
from forms_s08f import forms, groups
from pools_s08f import inputs
from faces_s08d import reverse
from run_s08c import save


def cost(x,edge):
    def one(a,i,j):
        left,right = (x[i][-1],x[j][0]) if a else (x[i][:,-1],x[j][:,0])
        return int(np.abs(left.astype(int)-right).sum())
    return one(*edge)+one(*reverse(edge))


def neighbour(grid,t,axis,outgoing):
    mask = (grid//2)==t//2
    if mask.sum()!=1:
        raise ValueError("Missing or repeated tile")
    r,c = np.argwhere(mask)[0]
    back = int(t!=grid[r,c])
    step = 1 if outgoing else -1
    r += step*axis
    c += step*(1-axis)*(1-2*back)
    if not (0<=r<len(grid) and 0<=c<grid.shape[1]):
        return None
    return int(grid[r,c])^back


def run(folder):
    folder = Path(folder)
    x,keys = forms()
    examples = json.loads((folder/"examples.json").read_text())
    rows = []
    for ex in examples:
        _,arm,rep,k,_ = ex["tag"].split("_")
        _,_,ids,idx,_ = next(r for r in inputs(keys,401,int(rep),groups(int(rep)))
                             if r[0]==arm and r[1]==int(k)-1)
        present = set(idx)
        for e in ex["edges"]:
            if e["correct"]:
                continue
            axis,i,j = e["edge"]
            i,j = int(idx[i]),int(idx[j])
            false_cost = cost(x,(axis,i,j))
            for t,outgoing in ((i,True),(j,False)):
                grid = next(keys[z] for z in ids if np.any(keys[z]//2==t//2))
                true = neighbour(grid,t,axis,outgoing)
                true_cost = "" if true is None else cost(x,(axis,t,true) if outgoing else (axis,true,t))
                rows.append(dict(group=ex["tag"],edge=str(e["edge"]),endpoint="from" if outgoing else "to",
                                 source=t,correct=true,status="outer" if true is None else
                                 ("present" if true in present else "missing"),
                                 false_cost=false_cost,true_cost=true_cost))
    save(folder/"neighbours.csv",rows)


if __name__=="__main__":
    run(sys.argv[1])
