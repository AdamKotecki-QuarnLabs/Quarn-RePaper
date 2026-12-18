"""Frozen graph, measured pixel geometry, then separate reference scoring."""
import argparse, csv, json, math
from pathlib import Path
import numpy as np
from reciprocal_s10ab import load,write,digest,short_edges,permute,rev,witnesses,reference,evaluate
from geometry_s10ac import Geometry,metric

ARMS=('original','xy','strict','loose','recip_loose')
def gates(g,both):
    if g is None:return (True,False,False,False,False)
    x,y,c=g['dx'],g['dy'],g['collision']
    xy=x<=8 and y<=16;loose=x<=12 and y<=32 and c<=.03
    return True,xy,xy and c<=.01,loose,loose and both

def predict(e,short,h,d,geo,details=False):
    long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    out={m:{} for m in ARMS};count={m:0 for m in ARMS};diag=[]
    for a,rows in e.items():
        for m in ARMS:out[m][str(a)]=[]
        for b,l,s,r in rows:
            scores={m:0. for m in ARMS}
            for side,(u,v,t) in enumerate(((a,b,l),rev(a,b,l,h))):
                best={m:0. for m in ARMS}
                for C,D,val,res,lo,both in witnesses(u,v,t,short,long,h,d):
                    g=geo.cycle(u,v,t,C,D,long[C][D][0])
                    ok=gates(g,both)
                    for m,k in zip(ARMS,ok):
                        if k:best[m]=max(best[m],val);count[m]+=1
                    if details:diag.append(dict(root=a,dst=b,side=side,ids=[u,v,C,D],score=val,residual=res,both=both,geometry=g,pass_=[m for m,k in zip(ARMS,ok) if k]))
                for m in ARMS:scores[m]+=best[m]
            for m in ARMS:out[m][str(a)].append(dict(dst=b,lag=l,score=s,rank=r,support=round(scores[m],8)))
    return out,count,diag

def generate(repo,src,aa,rect,out):
    for folder,names in ((src,['frozen.sha256','family.sha256']),(aa,['frozen.sha256'])):
        for name in names:
            for line in (folder/name).read_text().splitlines():
                h,f=line.split();assert digest(folder/f)==h,f
    e={int(i):v for i,v in load(src/'edges.json').items()};g=load(aa/'geometry.json');h,d=g['h'],g['d']
    with np.load(rect) as z:
        imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    assert metric(imgs)==(h,d)
    geo=Geometry(imgs);sh=short_edges(repo/'docs/S09e/color.csv');rng=np.random.default_rng(2026121807)
    arms={'physical':sh,**{f'null{i:02d}':permute(sh,h,rng) for i in range(20)}}
    orig=load(aa/'predictions.json');allp={}; stats={}
    for name,p in arms.items():
        allp[name],stats[name],diag=predict(e,p,h,d,geo,name=='physical')
        for k,rows in allp[name]['original'].items():
            assert all(x['support']==y['support'] for x,y in zip(rows,orig[name][k])),(name,k)
        if diag:write(out/'witnesses.json',diag)
        print(name,stats[name],flush=True)
    write(out/'predictions.json',allp);write(out/'witness_stats.json',stats)
    (out/'frozen.sha256').write_text(''.join(f'{digest(out/n)}  {n}\n' for n in ('predictions.json','witness_stats.json','witnesses.json')))
def assess(repo,out):
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert digest(out/f)==h
    p=load(out/'predictions.json');ref=reference(repo/'docs/S09h/directions.csv')
    assert len(ref)==72 and sum(map(len,ref.values()))==78
    results={name:{m:{str(w):evaluate(v,ref,w) for w in (0,1,2)} for m,v in arms.items()} for name,arms in p.items()}
    write(out/'results.json',results)
    for m in ARMS:print(m,results['physical'][m], 'null weight1', [results[k][m]['1']['first'] for k in results if k.startswith('null')])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('repo',type=Path);p.add_argument('src',type=Path);p.add_argument('aa',type=Path);p.add_argument('rect',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    if a.action=='generate':generate(a.repo,a.src,a.aa,a.rect,a.out)
    else:assess(a.repo,a.out)
