"""Reproduce the controls, then evaluate fixed filters on new masks."""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
import json
import numpy as np
from run_s08e import previous,measure,reference,contacts,fingerprint,sample,N,mix,partition,ROOT,digest
from run_s08f import save,encode
from report_s08f import read
from forms_s08f import sheet,split_pair,SHAPE
from guard_s08g import describe,border,controls,split

SOURCE=None


def load(archive,name,first):
    if name.startswith("forms"):
        offset=5 if name=="forms_new" else 0
        pages=[split_pair(sheet(t,c,0),sheet(t,c,1))
               for t in range(5) for c in range(offset,offset+5)]
        return np.concatenate(pages),np.arange(0,2*N*25,2).reshape(25,*SHAPE)
    pages,keys=[],[]
    for i in range(first,first+20,4):
        _,x,gs=sample(archive,name,i,0)
        keys.extend([g+len(pages)*4*N for g in gs])
        pages.append(x)
    return np.concatenate(pages),keys


def audit_rim(features,keys):
    for k,g in enumerate(keys):
        actual=predicted=hit=0
        for (r,c),t in np.ndenumerate(g):
            for d,outer in enumerate((c==0,c+1==g.shape[1],r==0,r+1==len(g))):
                flag=border(features[t][d],features[t^1][d^int(d<2)])
                actual+=int(outer)
                predicted+=int(flag)
                hit+=int(flag and outer)
        yield dict(sheet=k+1,edges=4*g.size,outer=actual,detected=hit,missed=actual-hit,
                   false_positive=predicted-hit)


def confirm(name,rep,start,size,counts,sig,ids):
    forms=name.startswith("forms")
    folder=ROOT/("S08f" if forms else "S08e")
    def matches(r):
        if int(r["rep"])!=rep:
            return False
        if forms:
            return r["stage"]=="forms" and r["arm"]=="same" and int(r["pool"])==start//5+1
        return (r["stage"] in ("known","test") and r["data"]==name and
                int(r["pool"])==size and int(r["first"])==2*ids[0]-1)
    old=next(r for r in read(folder/("pools.csv" if forms else "main_batches.csv")) if matches(r))
    signatures=[r["signature"] if forms else encode(r["signature"],ids)
                for r in read(folder/"events.csv") if matches(r) and int(r["cross"])]
    if (any(int(old[k])!=v for k,v in counts.items()) or
            sorted(sig)!=sorted(e for s in signatures for e in s.split("|"))):
        raise ValueError(("Control changed",name,rep,start,sig,signatures))


def evaluate(images,features,grids,meta,ids):
    parts,_,_=previous(images)
    masks=controls(features,parts)
    variants={"base":parts}
    for key,blocked in masks.items():
        variants[key]=split(parts,blocked) if blocked else parts
    # Source labels enter only after every output layout has been frozen.
    owner,truth,_=reference(grids)
    base=contacts(parts)
    rows=[]
    for key,out in variants.items():
        actual=contacts(out)
        lost=base-actual
        if not actual<=base or not lost<=masks.get(key,set()):
            raise ValueError("Unexpected change in geometry")
        stats=measure(out,grids)
        sig=encode("|".join(fingerprint(grids,actual-truth,owner)),ids)
        if stats["cross"]!=(len(sig.split("|")) if sig else 0):
            raise ValueError("Unaccounted cross contacts")
        if key=="base" and meta["phase"]=="control":
            confirm(meta["data"],meta["rep"],meta["start"],len(ids),stats,
                    sig.split("|") if sig else [],ids)
        rows.append(dict(**meta,method=key,**stats,flagged=len(masks.get(key,set())),
                         removed=len(lost),lost_correct=len(lost&truth),signature=sig))
    return rows


def trial(job):
    name,first,phase,rep,size=job
    x,keys,features=SOURCE
    order,grids=mix(keys,401 if name.startswith("forms") else first,rep)
    rows=[]
    for start,idx,gs in partition(grids,size):
        if phase=="control" and name=="D3" and start!=8:
            continue
        initial=(first-1)//2+start+1
        ids=list(range(initial,initial+size))
        meta=dict(phase=phase,data=name,rep=rep,first=first,start=start,sheets=" ".join(map(str,ids)))
        ix=order[idx]
        rows.extend(evaluate(x[ix],[features[i] for i in ix],gs,meta,ids))
    return rows


def schedule(name,first):
    if name=="D2":
        for rep in [1,11,21]:
            yield "control",rep,5
        reps=range(200,232)
    elif name=="D3":
        if first==81:
            yield "control",10,2
        reps=range(200,205)
    elif name=="forms":
        yield "control",100,5
        reps=range(200,210)
    elif name=="forms_new":
        reps=range(210,220)
    else:
        raise ValueError(name)
    for rep in reps:
        yield "test",rep,5


def run(archive,dest):
    global SOURCE
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("DeepRec archive mismatch")
    dest=Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    records,checks=[],[]
    for name,first in [('D2',1),('forms',1),('D3',81),('D3',1),('D3',21),('D3',41),('D3',61),('forms_new',1)]:
        x,keys=load(archive,name,first)
        features=describe(x)
        SOURCE=x,keys,features
        checks.extend(dict(data=name,first=first,**r) for r in audit_rim(features,keys))
        jobs=[(name,first,*j) for j in schedule(name,first)]
        # Linux fork shares read-only source pixels for all masks.
        with ProcessPoolExecutor(5,mp_context=get_context("fork")) as executor:
            for rows in executor.map(trial,jobs):
                records.extend(rows)
                print(name,first,rows[0]["rep"],flush=True)
        SOURCE=None
        del x,features
        save(dest/"pools.csv",records)
        save(dest/"boundary.csv",checks)


if __name__=="__main__":
    run(*sys.argv[1:])
