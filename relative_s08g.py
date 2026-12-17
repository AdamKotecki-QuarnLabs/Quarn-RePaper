"""Exploratory D2 only. Use local paper brightness for a shadow at the edge."""
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
import sys
import json
import numpy as np
from run_s08g import (load,describe,audit_rim,previous,controls,split,contacts,mix,partition,
                      measure,reference,fingerprint,encode,save,read,ROOT,digest)
from report_s08g import grouped,signatures,pair

DATA=None


def shade(planes):
    bg=np.median(planes[:,4:4+planes.shape[1]//2],axis=(1,2))
    return (planes[:,0]<bg[:,None]-16).mean(axis=1)>=.7


def adaptive(images,fixed):
    if len(images)!=len(fixed):
        raise ValueError("Inconsistent inputs")
    values=[]
    for start in range(0,len(images),128):
        x=images[start:start+128]
        y=x.transpose(0,2,1)
        values.extend(zip(shade(y),shade(y[:,::-1]),shade(x),shade(x[:,::-1])))
    return [tuple(replace(s,shade=bool(v)) for s,v in zip(row,flags))
            for row,flags in zip(fixed,values)]


def trial(rep):
    x,keys,features=DATA
    order,grids=mix(keys,1,rep)
    rows=[]
    phase="control" if rep<200 else ("dev" if rep<232 else "fresh")
    for start,idx,gs in partition(grids,5):
        ix=order[idx]
        parts,_,_=previous(x[ix])
        versions={"base":parts}
        for name,f in features.items():
            blocked=controls([f[i] for i in ix],parts)["border"]
            versions[name]=split(parts,blocked) if blocked else parts
        owner,truth,_=reference(gs)
        ids=list(range(start+1,start+6))
        for name,out in versions.items():
            stats=measure(out,gs)
            edges=contacts(out)
            if not edges<=contacts(parts):
                raise ValueError("Introduced edge")
            sig=encode("|".join(fingerprint(gs,edges-truth,owner)),ids)
            rows.append(dict(phase=phase,rep=rep,start=start,method=name,**stats,signature=sig))
    return rows


def run(archive,folder):
    global DATA
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Invalid archive")
    folder=Path(folder)
    old={(r["rep"],r["start"],r["method"]):r for r in read(folder/"pools.csv") if r["data"]=="D2"}
    x,keys=load(archive,"D2",1)
    f=describe(x)
    DATA=x,keys,{"border":f,"relative":adaptive(x,f)}
    save(folder/"relative_boundary.csv",list(audit_rim(DATA[2]["relative"],keys)))
    rows=[]
    with ProcessPoolExecutor(4,mp_context=get_context("fork")) as executor:
        for batch in executor.map(trial,[1,11,21,*range(200,264)]):
            for r in batch:
                if r["phase"]!="fresh" and r["method"]!="relative":
                    ref=old[str(r["rep"]),str(r["start"]),r["method"]]
                    if any(str(v)!=ref[k] for k,v in r.items() if k!="phase"):
                        raise ValueError("S08g replay changed")
            rows.extend(batch)
            print(batch[0]["rep"],flush=True)
    save(folder/"relative_pools.csv",rows)
    summary=[]
    for (phase,method),v in grouped(rows,("phase","method")).items():
        sums={k:sum(r[k] for r in v) for k in ("available","correct","cross","within","mixed","clean4")}
        sites={e for r in v for e in signatures(r)}
        summary.append(dict(phase=phase,method=method,pools=len(v),**sums,
                            sites=len(sites),pairs=len({pair(e) for e in sites})))
    save(folder/"relative_summary.csv",summary)


if __name__=="__main__":
    run(*sys.argv[1:])
