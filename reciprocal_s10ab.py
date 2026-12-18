"""Re-enumeration of frozen graph witnesses; no access to pixel masks or key in predict."""
import csv, json, math, hashlib, argparse
from pathlib import Path
import numpy as np

def load(p): return json.loads(p.read_text())
def write(p,x): p.write_text(json.dumps(x,indent=2)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def short_edges(p):
    z={}
    for r in csv.DictReader(p.open()):
        if r['side'] not in 'BT': continue
        i=2*(int(r['src'])-1)+int(r['side']=='T')
        j=2*(int(r['dst'])-1)+(i%2^1^int(r['turn']))
        z.setdefault(i,{})[j]=int(r['side_rank'])
    return z
def permute(short,h,rng):
    order=np.arange(len(h)//2)
    for group in np.array_split(np.argsort(np.asarray(h)[::2],kind='stable'),10): order[group]=rng.permutation(group)
    p=(2*order[:,None]+np.arange(2)).ravel()
    return {int(p[i]):{int(p[j]):r for j,r in v.items()} for i,v in short.items()}
def rev(a,b,l,h): return b^1,a^1,l+h[b]-h[a]
def reciprocal(a,b,l,long,h):
    u,v,t=rev(a,b,l,h)
    r=long.get(u,{}).get(v)
    return r is not None and abs(r[0]-t)<=12
ARMS=('original','vertical16','long_recip','all_recip')
def witnesses(a,b,l,short,long,h,d):
    for c,rc in sorted(short.get(a,{}).items(),key=lambda x:x[1]):
        C=c^1
        for q,rq in sorted(short.get(b,{}).items(),key=lambda x:x[1]):
            D=q^1
            if len({a//2,b//2,C//2,D//2})!=4:continue
            cd=long.get(C,{}).get(D)
            if cd is None:continue
            t,rr=cd
            residual=abs(l+d[b]+d[q]-h[q]-(d[a]+d[c]-h[c])-t)
            if residual>=32:continue
            v=(1-residual/32)/math.sqrt(rc*rq*rr)
            lo=reciprocal(a,b,l,long,h) and reciprocal(C,D,t,long,h)
            both=lo and a in short.get(c,{}) and b in short.get(q,{})
            yield (C,D,v,residual,lo,both)
def predict(e,short,h,d,extension=False):
    long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    out={m:{} for m in ARMS}; cycles={}; count={m:0 for m in ARMS}
    for a,rows in e.items():
        for m in ARMS:out[m][str(a)]=[]
        for b,l,s,r in rows:
            scores={m:0. for m in ARMS}
            for side,(u,v,t) in enumerate(((a,b,l),rev(a,b,l,h))):
                best={m:0. for m in ARMS}
                for C,D,val,res,lo,both in witnesses(u,v,t,short,long,h,d):
                    ok=(True,res<16,lo,both)
                    for m,k in zip(ARMS,ok):
                        if k:best[m]=max(best[m],val);count[m]+=1
                    if extension and side==0:
                        cycles.setdefault((u,C),set()).add((v,D))
                for m in ARMS:scores[m]+=best[m]
            for m in ARMS:out[m][str(a)].append(dict(dst=b,lag=l,score=s,rank=r,support=round(scores[m],8)))
    # two neighboring cycles, shared directed short link, all six physical pieces distinct
    group_roots=set(); groups=0
    for (a,c),nextcols in cycles.items():
        for b,d0 in nextcols:
            for x,y in cycles.get((b,d0),()):
                if len({k//2 for k in (a,c,b,d0,x,y)})==6:groups+=1;group_roots.add(a)
    return out,dict(witness_counts=count,groups_2x3=groups,group_roots=len(group_roots))
def generate(repo,src,aa,out):
    for folder,names in ((src,['frozen.sha256','family.sha256']),(aa,['frozen.sha256'])):
        for name in names:
            for line in (folder/name).read_text().splitlines():
                h,f=line.split();assert digest(folder/f)==h,f
    e={int(i):v for i,v in load(src/'edges.json').items()};g=load(aa/'geometry.json');h,d=g['h'],g['d']
    sh=short_edges(repo/'docs/S09e/color.csv');rng=np.random.default_rng(2026121807)
    arms={'physical':sh,**{f'null{i:02d}':permute(sh,h,rng) for i in range(20)}}
    orig=load(aa/'predictions.json'); allp={}; stats={}
    for name,p in arms.items():
        allp[name],stats[name]=predict(e,p,h,d,extension=True)
        for k,rows in allp[name]['original'].items():
            assert all(x['support']==y['support'] for x,y in zip(rows,orig[name][k])),(name,k)
    write(out/'predictions.json',allp);write(out/'witness_stats.json',stats)
    (out/'frozen.sha256').write_text(''.join(f'{digest(out/n)}  {n}\n' for n in ('predictions.json','witness_stats.json')))
def reference(p):
    ref={}
    for r in csv.DictReader(p.open()):
        i=2*(int(r['src'])-1)+int(r['side']=='L')
        j=2*(int(r['dst'])-1)+(i%2^int(r['turn']))
        ref.setdefault(i,[]).append((j,float(r['reference'])))
    return ref
def hit(x,rr):return {j for j,(k,y) in enumerate(rr) if x['dst']==k and abs(x['lag']-y)*.21<=6.0002}
def evaluate(p,ref,w):
    out=dict(first=0,top3=0,first_directions=0,top3_directions=0,gained=0,lost=0,supported=sum(x['support']>0 for v in p.values() for x in v))
    for i,rr in ref.items():
        rows=p.get(str(i),[]);base=bool(rows and hit(rows[0],rr))
        rank=sorted(rows,key=lambda x:(-(x['score']+w*x['support']),x['rank']))
        a=hit(rank[0],rr) if rank else set();b=set().union(*(hit(x,rr) for x in rank[:3]))
        out['first']+=bool(a);out['top3']+=bool(b);out['first_directions']+=len(a);out['top3_directions']+=len(b)
        out['gained']+=bool(a) and not base;out['lost']+=base and not a
    return out
def assess(repo,out):
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert digest(out/f)==h
    p=load(out/'predictions.json');ref=reference(repo/'docs/S09h/directions.csv')
    assert len(ref)==72 and sum(map(len,ref.values()))==78
    results={name:{m:{str(w):evaluate(v,ref,w) for w in (0,1,2)} for m,v in arms.items()} for name,arms in p.items()}
    write(out/'results.json',results)
    for m in ARMS:
        print(m,results['physical'][m], 'null weight1', [results[k][m]['1']['first'] for k in results if k.startswith('null')])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('repo',type=Path);p.add_argument('src',type=Path);p.add_argument('aa',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    if a.action=='generate':generate(a.repo,a.src,a.aa,a.out)
    else:assess(a.repo,a.out)
