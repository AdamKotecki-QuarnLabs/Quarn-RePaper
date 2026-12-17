"""Paired experiment on partial reconstructions. The key is used only for scoring."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from run_s08b import ROOT,SEED,sample,digest,reference,measure
from context_s08b import scores,edge_matrices,grow
from stress_s08b import damage
from group_s08c import prepare,features,contacts

STAGES = {"dev":[1,2,3,5,6,7,8,9],"test":range(10,15),"remix":range(15,20)}


def source(archive,data,first,stage):
    if stage!="remix":
        return sample(archive,data,first,0)
    return remix(archive,data,first)



def remix(archive,data,first):
    """Re-pair A/B + C/D as A/C + B/D. Each new back is mirrored once."""
    _,x,(a,c) = sample(archive,data,first,0)
    return regroup(x,a,c,first)


def regroup(x,a,c,first):
    i,j,k,l = range(first,first+4)
    name = f"{i:02}-{k:02}+{j:02}-{l:02}"
    order = np.concatenate([np.stack([a,c[:,::-1]],axis=-1).ravel(),
                            np.stack([a[:,::-1]^1,c^1],axis=-1).ravel()])
    if sorted(order.tolist())!=list(range(len(x))):
        raise ValueError("Invalid pairing")
    keys = np.arange(0,len(order),2).reshape(2,*a.shape)
    return name,x[order],keys


def experiment(archive,data,first,stage):
    name,x,keys = source(archive,data,first,stage)
    cost = edge_matrices(x)
    dice = [next(scores(x,a,(1,))) for a in range(2)]
    rows,details = [],[]
    for rep in STAGES[stage]:
        order,grids = damage(keys,rep,np.random.default_rng([SEED,81,first,rep]))
        idx = np.ix_(order,order)
        c,d = [m[idx] for m in cost],[m[idx] for m in dice]
        old,base,full,links,raw,extra = prepare(c,d)
        group_rows = list(features(x[order],old,full,links,raw,d))
        guard,_ = grow(len(order)//2,base,[e for e in extra if d[e[0]][e[1],e[2]]<=0.25])
        methods = dict(s08=old,w1=full,guard=guard)
        from decide_s08c import choose
        methods["anchor"] = choose(old,full,group_rows,True)[0]
        methods["group"] = choose(old,full,group_rows)[0]
        truth = reference(grids)[1]
        orig = contacts(old)
        for k,ids,new,attrs in group_rows:
            details.append(dict(data=data,batch=name,rep=rep,group=k,**attrs,
                                wrong=len(set(new)-truth)))
        for method,out in methods.items():
            now = contacts(out)
            if not orig<=now:
                raise ValueError("Base contact lost")
            if method in ("group","anchor") and not now<=contacts(full):
                raise ValueError("Unexpected additional contact")
            rows.append(dict(data=data,batch=name,rep=rep,method=method,**measure(out,grids),
                             new_ok=len((now-orig)&truth),new_wrong=len(now-orig-truth)))
    return rows,details


def save(path,rows):
    with path.open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(archive,dest,stage):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    if stage!="dev" and not (ROOT/"S08c/selection.md").is_file():
        raise ValueError("Freeze choice before evaluation")
    jobs = [(archive,a,i,stage) for a,n in [("D3",100),("D2",20)] for i in range(1,n+1,4)]
    rows,details = [],[]
    with ProcessPoolExecutor(4) as pool:
        for a,b in pool.map(worker,jobs):
            rows.extend(a)
            details.extend(b)
    if stage=="dev":
        with (ROOT/"S08b/guard.csv").open() as f:
            ref = {(r['data'],r['batch'],r['method']):r for r in csv.DictReader(f)}
        for r in rows:
            if r["method"] in ("anchor","group"):
                continue
            expected = ref[r["data"],str(r["rep"])+":"+r["batch"],r["method"]]
            if any(str(v)!=expected[k] for k,v in r.items() if k not in ("batch","rep")):
                raise ValueError("S08b mismatch")
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    save(dest/(stage+".csv"),rows)
    save(dest/(stage+"_groups.csv"),details)


def worker(args):
    return experiment(*args)


if __name__=="__main__":
    run(*sys.argv[1:])
