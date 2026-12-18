"""Frozen ranking diversity; evaluate only after writing and hashing predictions."""
import argparse,csv
from pathlib import Path
from collections import defaultdict
from reciprocal_s10ab import load,write,digest,reference,hit
from short_s10z import key
from grow_s10ae import rank
ARMS=('score','first','new','joint')
def edge(g):
    return g['ids'][g['anchor']],g['ids'][4]
def pair(g):
    return tuple(sorted(x//2 for x in edge(g)))
def first(g):return g['ids'][1]//2
def ordered(gs):return sorted(gs,key=lambda g:(-g['score'],g['ids'],g['anchor']))
def select(rows,mode,k=3):
    if not rows:return []
    if mode=='score':return rows[:k]
    selected=[rows[0]];remain=rows[1:]
    while remain and len(selected)<k:
        f={first(g) for g in selected};p={pair(g) for g in selected}
        def novelty(g):
            a,b=int(first(g) not in f),int(pair(g) not in p)
            return {'first':a,'new':b,'joint':a+b}[mode]
        i=max(range(len(remain)),key=lambda i:novelty(remain[i]))
        selected.append(remain.pop(i))
    return selected
def verify(folder):
    for line in (folder/'frozen.sha256').read_text().splitlines():
        h,n=line.split();assert digest(folder/n)==h,n
def generate(ae,out):
    verify(ae);pred={};baseline=load(ae/'top3.json')
    for name,gs in load(ae/'groups.json').items():
        by=defaultdict(list)
        for g in gs:by[str(g['ids'][0])].append(g)
        pred[name]={}
        for k,r in by.items():
            r=ordered(r);v={m:select(r,m) for m in ARMS}
            assert v['first']==baseline[name]['five'][k]['top']
            pred[name][k]=v
    write(out/'predictions.json',pred)
    (out/'frozen.sha256').write_text(f"{digest(out/'predictions.json')}  predictions.json\n")
def evaluator(repo,src):
    ref=reference(repo/'docs/S09h/directions.csv')
    sh={key(r) for r in csv.DictReader((repo/'docs/S09e/pairs.csv').open()) if r['axis']=='Y' and r['mode']=='combined'}
    long={(int(i),j):l for i,rs in load(src/'edges.json').items() for j,l,s,r in rs}
    def known(u,v,l):return bool(hit({'dst':v,'lag':l},ref.get(u,[])))
    def eval(g):
        a,b,c,d=g['ids'][:4];u,v=edge(g)
        return dict(first=known(a,b,long[a,b]),second=known(c,d,long[c,d]),short=sum([(a,c^1) in sh,(b,d^1) in sh]),new=known(u,v,g['lag']))
    return eval
def stats(by,ev):
    dirs=set();pairs=set();roots=0;initial=0;newdiv=0;firstdiv=0;hits=0
    for gs in by.values():
        sc=[ev(g) for g in gs]
        roots+=any(x['new'] for x in sc);initial+=any(x['first'] for x in sc)
        newdiv+=len({pair(g) for g in gs})>=2;firstdiv+=len({first(g) for g in gs})>=2
        for g,x in zip(gs,sc):
            if x['new']:dirs.add(edge(g));pairs.add(pair(g));hits+=1
    return dict(first=initial,new_roots=roots,new_dirs=len(dirs),new_pairs=len(pairs),new_diverse=newdiv,first_diverse=firstdiv,new_occurrences=hits)
def assess(repo,src,ae,out):
    verify(ae);verify(out);ev=evaluator(repo,src);results={}
    for name,by in load(out/'predictions.json').items():
        results[name]={m:stats({k:v[m] for k,v in by.items()},ev) for m in ARMS}
    for name,gs in load(ae/'groups.json').items():
        by=defaultdict(list)
        for g in gs:by[g['ids'][0]].append(g)
        by={k:ordered(v) for k,v in by.items()}
        for n in (1,3,12,None):results[name]['rank_'+str(n)]=stats({k:v[:n] for k,v in by.items()},ev)
    write(out/'results.json',results)
    print(results['physical'])
def blind(repo,src,ae,out):
    verify(ae);verify(out)
    assert (out/'blind_choices.sha256').read_text().split()[0]==digest(out/'blind_choices.json')
    ev=evaluator(repo,src);choices={r['plansza']:r for r in load(out/'blind_choices.json')};mapping=load(ae/'blind_mapping.json')
    assert set(choices)==set(mapping)
    base=load(ae/'top3.json')['physical']['five'];rows=[]
    for n,r in mapping.items():
        opts=r['options'];g=base[str(r['root'])]['top'][0];b=next(k for k,v in opts.items() if v==g)
        ch=choices[n]['wybor'];assert ch in {*opts,'żaden','nierozstrzygalne'}
        rows.append(dict(case=n,geometric=b,blind=ch,all={k:ev(v) for k,v in opts.items()},geometry=ev(g),agent=ev(opts[ch]) if ch in opts else None))
    write(out/'blind_audit.json',rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');[p.add_argument(x,type=Path) for x in ('repo','src','ae','out')];a=p.parse_args()
    if a.action=='generate':generate(a.ae,a.out)
    elif a.action=='assess':assess(a.repo,a.src,a.ae,a.out)
    else:blind(a.repo,a.src,a.ae,a.out)
