"""Diagnostic enrichment by partial key, separate blinded decisions."""
import argparse,random
from pathlib import Path
import numpy as np
from reciprocal_s10ab import load,write,digest
from diversity_s10af import verify,pair,evaluator
from context_s10ag import draw,audit as blind_audit,ARMS
SEED=2026121821
QUOTAS={'recovery':6,'preserve':3,'unknown':3}
def strata(pred,excluded,ev):
    pools={k:[] for k in QUOTAS}
    for k,v in sorted(pred.items(),key=lambda x:int(x[0])):
        gs=v['new']
        if int(k) in excluded or len(gs)!=3 or len({pair(g) for g in gs})!=3:continue
        hits=[ev(g)['new'] for g in gs]
        if sum(hits)>1:continue
        label='preserve' if hits[0] else 'recovery' if any(hits) else 'unknown'
        pools[label].append((int(k),gs,pair(gs[hits.index(True)]) if any(hits) else None))
    return pools
def select(pools):
    rng=random.Random(SEED);used=set();chosen=[];counts={}
    for label,q in QUOTAS.items():
        v=pools[label].copy();rng.shuffle(v);n=0
        for k,gs,p in v:
            if p is not None and p in used:continue
            if p is not None:used.add(p)
            chosen.append((label,k,gs));n+=1
            if n==q:break
        counts[label]=n
    rng.shuffle(chosen);mapping={};labels={}
    for i,(label,k,gs) in enumerate(chosen,1):
        maps={}
        for arm in ARMS:
            ids=list(range(3));rng.shuffle(ids);maps[arm]={chr(65+j):v for j,v in enumerate(ids)}
        case=f'{i:02}';mapping[case]=dict(root=k,options=gs,order=maps);labels[case]=label
    return mapping,labels,counts
def generate(repo,src,ae,af,ag,ac,out):
    for p in (ae,af,ag,ac):verify(p)
    excluded={r['root'] for p in (ae/'blind_mapping.json',ag/'mapping.json') for r in load(p).values()}
    pools=strata(load(af/'predictions.json')['physical'],excluded,evaluator(repo,src))
    mapping,labels,counts=select(pools)
    with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    for arm in ARMS:
        (out/arm).mkdir(exist_ok=True)
        (out/arm/'INSTRUKCJA.txt').write_text((ag/arm/'INSTRUKCJA.txt').read_text())
    for case,r in mapping.items():draw(imgs,r,out,case)
    write(out/'mapping.json',mapping);write(out/'labels.json',labels);write(out/'sample.json',dict(population={k:len(v) for k,v in pools.items()},counts=counts,seed=SEED,excluded=len(excluded)))
    files=[out/'mapping.json',out/'sample.json',out/'labels.json']+[p for arm in ARMS for p in sorted((out/arm).iterdir())]
    (out/'frozen.sha256').write_text(''.join(f'{digest(p)}  {p.relative_to(out)}\n' for p in files))
def audit(repo,src,out):
    blind_audit(repo,src,out);rows=load(out/'audit.json');labels=load(out/'labels.json');summary=load(out/'summary.json')
    bands={}
    for label in QUOTAS:
        rs=[r for r in rows if labels[r['case']]==label];n=len(rs)
        assert all((r['baseline'] if label=='preserve' else (not r['baseline'] and any(r['known'])) if label=='recovery' else not any(r['known'])) for r in rs)
        bands[label]=dict(n=n,baseline=sum(r['baseline'] for r in rs),uniform_expected=sum(sum(r['known'])/len(r['known']) for r in rs),arms={})
        for arm in ARMS:
            xs=[r['choices'][arm] for r in rs];bands[label]['arms'][arm]=dict(confirmed=sum(x['hit']==True for x in xs),chosen=sum(x['index'] is not None for x in xs),leader=sum(x['index']==0 for x in xs))
    summary['strata']=bands;write(out/'diagnostic.json',summary);print(summary)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action');a.add_argument('paths',nargs='+',type=Path);p=a.parse_args();(generate if p.action=='generate' else audit)(*p.paths)
