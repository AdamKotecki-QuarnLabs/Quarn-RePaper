"""One-piece extensions from frozen four-piece masks, no key during generation."""
import argparse, csv,math,random
from pathlib import Path
import numpy as np
from reciprocal_s10ab import load,write,digest,short_edges,permute,witnesses,reference,hit,reciprocal
from geometry_s10ac import Geometry,metric,overlap
from cycle_s10ac import gates
from groups_s10ad import panel
def extensions(q,e,long,geo,h):
    a,b,c,d=q['ids'];p=[tuple(v) for v in q['geometry']['pos']];alt=p[:3]+[tuple(q['geometry']['alternative'])]
    for anchor in (1,3):
        u=q['ids'][anchor]
        for j,l,s,r in e.get(u,[]):
            if j//2 in {x//2 for x in q['ids']}:continue
            dx=geo.long(u,j,l)
            if dx is None:continue
            def place(ps):
                x,y=ps[anchor];return (x+dx,y+l)
            p1,p2=place(p),place(alt)
            def col(ps,pos):
                return max(overlap(geo.m[i],geo.m[j],pos[0]-v[0],pos[1]-v[1]) for i,v in zip(q['ids'],ps))
            collision=max(q['geometry']['collision'],col(p,p1),col(alt,p2))
            if collision>.03:continue
            yield dict(ids=q['ids']+[j],pos=p+[p1],anchor=anchor,lag=l,score=q['score']+1/math.sqrt(r),collision=collision,strict=collision<=.01,recip=q['recip'] and reciprocal(u,j,l,long,h))
def cycles(e,sh,h,d,geo):
    long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    for a,rows in e.items():
        for b,l,s,r in rows:
            for C,D,val,res,lo,both in witnesses(a,b,l,sh,long,h,d):
                g=geo.cycle(a,b,l,C,D,long[C][D][0]);ok=gates(g,both)
                if ok[3]:yield dict(ids=[a,b,C,D],score=val,geometry=g,pos=g['pos'],recip=bool(ok[4]))
def rank(gs):
    by={}
    for g in gs:by.setdefault(str(g['ids'][0]),[]).append(g)
    out={}
    for k,rows in by.items():
        order=sorted(rows,key=lambda g:(-g['score'],g['ids'],g.get('anchor',0)))
        top=[];seen=set()
        for g in order:
            j=g['ids'][1]//2
            if j not in seen:top.append(g);seen.add(j)
            if len(top)==3:break
        top += [g for g in order if g not in top][:3-len(top)]
        out[k]=dict(count=len(order),top=top)
    return out
def generate(repo,src,aa,ac,out):
    for folder,names in ((src,['frozen.sha256','family.sha256']),(aa,['frozen.sha256']),(ac,['frozen.sha256'])):
        for name in names:
            for line in (folder/name).read_text().splitlines():
                h,f=line.split();assert digest(folder/f)==h,f
    e={int(i):v for i,v in load(src/'edges.json').items()};long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    g=load(aa/'geometry.json');h,d=g['h'],g['d']
    with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    assert metric(imgs)==(h,d);geo=Geometry(imgs);sh=short_edges(repo/'docs/S09e/color.csv');rng=np.random.default_rng(2026121807)
    arms={'physical':sh,**{f'null{i:02d}':permute(sh,h,rng) for i in range(20)}};counts={};tops={};groups={}
    for name,p in arms.items():
        q=list(cycles(e,p,h,d,geo))
        if name=='physical':
            old=[x for x in load(ac/'witnesses.json') if x['side']==0 and 'loose' in x['pass_']]
            assert [x['ids'] for x in q]==[x['ids'] for x in old]
        gs=[g for x in q for g in extensions(x,e,long,geo,h)]
        groups[name]=gs
        variants={'four':q,'five':gs,'strict':[g for g in gs if g['strict']],'recip':[g for g in gs if g['recip']]}
        tops[name]={m:rank(v) for m,v in variants.items()}
        counts[name]={m:dict(groups=len(v),roots=len(tops[name][m]),multiple=sum(x['count']>=2 for x in tops[name][m].values()),diverse=sum(len({g['ids'][1]//2 for g in x['top']})>=2 for x in tops[name][m].values())) for m,v in variants.items()}
        print(name,counts[name],flush=True)
    write(out/'groups.json',groups);write(out/'top3.json',tops);write(out/'counts.json',counts)
    folder=out/'panels';folder.mkdir(exist_ok=True);mapping={};prng=random.Random(2026121819)
    pool=sorted((int(k),v) for k,v in tops['physical']['five'].items() if v['count']>=2)
    for i,(k,v) in enumerate(prng.sample(pool,min(12,len(pool))),1):
        opts=v['top'].copy();prng.shuffle(opts);name=f'{i:02}';panel(imgs,opts,folder/f'{name}.png');mapping[name]=dict(root=k,options={chr(65+j):g for j,g in enumerate(opts)})
    write(out/'blind_mapping.json',mapping)
    files=['groups.json','top3.json','counts.json','blind_mapping.json']+[str(p.relative_to(out)) for p in sorted(folder.glob('*.png'))]
    (out/'frozen.sha256').write_text(''.join(f'{digest(out/n)}  {n}\n' for n in files))
def assess(repo,out,src):
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert digest(out/f)==h
    ref=reference(repo/'docs/S09h/directions.csv');e={int(i):v for i,v in load(src/'edges.json').items()}
    short=set()
    from short_s10z import key
    for r in csv.DictReader((repo/'docs/S09e/pairs.csv').open()):
        if r['axis']=='Y' and r['mode']=='combined':short.add(key(r))
    long={(i,j):l for i,rows in e.items() for j,l,s,r in rows}
    def hits(g):
        a,b,c,d=g['ids'][:4];x=[(a,b),(c,d)]
        lh=[bool(hit({'dst':v,'lag':long[u,v]},ref.get(u,[]))) for u,v in x];sh=[(a,c^1) in short,(b,d^1) in short]
        new=False
        if len(g['ids'])==5:
            u=g['ids'][g['anchor']];v=g['ids'][4];new=bool(hit({'dst':v,'lag':g['lag']},ref.get(u,[])))
        return lh,sh,new
    results={}
    for name,variants in load(out/'top3.json').items():
        results[name]={}
        for m,tops in variants.items():
            d=dict(covered=0,first=0,top3=0,long_hits=0,short_hits=0,new_hits=0,new_oracle_roots=0)
            for k,r in tops.items():
                scores=[hits(g) for g in r['top']];a,b,n=scores[0]
                if int(k) in ref:
                    d['covered']+=1;d['first']+=a[0];d['top3']+=any(x[0][0] for x in scores)
                d['long_hits']+=sum(a);d['short_hits']+=sum(b);d['new_hits']+=n;d['new_oracle_roots']+=any(x[2] for x in scores)
            results[name][m]=d
    write(out/'results.json',results);print('physical',results['physical'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('repo',type=Path);p.add_argument('src',type=Path);p.add_argument('aa',type=Path);p.add_argument('ac',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    if a.action=='generate':generate(a.repo,a.src,a.aa,a.ac,a.out)
    else:assess(a.repo,a.out,a.src)
