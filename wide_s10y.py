"""Frozen DARPA S09i edge matrix: breadth/depth and protected local families."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from paper_s09d import ranking
from loop_s10x import load_edges,reference,assess

def wide_edges(x,y,k=12):
    out={}
    for i,row in enumerate(x):
        seen={i//2}; opts=[]
        for j in np.argsort(-row,kind='stable'):
            if not np.isfinite(row[j]): break
            if j//2 in seen: continue
            seen.add(j//2)
            opts.append((int(j),int(y[i,j]),round(float(row[j]),6),len(opts)+1))
            if len(opts)==k: break
        if opts:out[i]=opts
    return out

def chain_pool(e,i,w,d):
    res=[]
    for j,l,s,_ in e.get(i,[])[:w]:
        for k,m,t,_ in e.get(j,[])[:d]:
            if len({i//2,j//2,k//2})==3:
                res.append(dict(ids=[i,j,k],lags=[l,m],score=round(s+t,6)))
    return sorted(res,key=lambda a:(-a['score'],a['ids']))

def unique(rows):
    out=[];seen=set()
    for r in rows:
        k=tuple(r['ids'])
        if k not in seen:out.append(r);seen.add(k)
    return out

def diverse(rows,k=3,protected=None):
    if not rows:return [protected] if protected else []
    pool=unique(([protected] if protected else [])+rows)
    picked=[];seen=set()
    for p in pool:
        j=p['ids'][1]//2
        if j in seen:continue
        picked.append(p);seen.add(j)
        if len(picked)==k:return picked
    return unique(picked+pool)[:k]

ARMS={'old3':(3,3),'old5':(5,5),'balanced':(6,6),'depth':(3,12),'breadth':(12,3),'full':(12,12)}

def generate(e):
    results={}
    for i in sorted(e):
        pools={a:chain_pool(e,i,*v) for a,v in ARMS.items()}
        if not pools['old3']:continue
        initial=pools['old3'][0]
        r1=diverse(pools['old3'])
        row={a:dict(count=len(p),plain=p[:3],diverse=diverse(p,protected=initial) if a!='old3' else r1)
             for a,p in pools.items()}
        row['protected6']=unique(r1+diverse(pools['breadth']))
        row['whole_pair_mutations']=sum(sum(a!=b for a,b in zip(initial['ids'][1:],v['ids'][1:]))==2 for v in pools['breadth'])
        results[str(i)]=row
    return results

def evaluate(pred,e,ref):
    def hits(i,opts):
        return [any(j==k and abs(y-l)*.21<=6.0002 for j,l,*_ in opts)
                for k,y in ref[i]]
    edge={}
    for k in (5,12):
        h=[hits(i,e.get(i,[])[:k]) for i in ref]
        edge[str(k)]=dict(directions=sum(sum(v) for v in h),roots=sum(any(v) for v in h))
    stats={};detail=[]
    for i in sorted(ref):
        row=pred.get(str(i),{})
        for a in ARMS:
            opts=row.get(a,{'count':0,'plain':[],'diverse':[]})
            for mode in ('plain','diverse'):
                p=opts[mode]
                v=[assess(c,ref) for c in p]
                detail.append(dict(root=i,arm=a+'_'+mode,count=opts['count'],top1_first=v[0][0] if v else 0,
                    top1_styki=sum(v[0]) if v else 0,oracle_first=max((q[0] for q in v),default=0),
                    oracle_styki=max(map(sum,v),default=0)))
        v=[assess(c,ref) for c in row.get('protected6',[])]
        detail.append(dict(root=i,arm='protected6',count=len(v),top1_first=v[0][0] if v else 0,top1_styki=sum(v[0]) if v else 0,
                           oracle_first=max((q[0] for q in v),default=0),oracle_styki=max(map(sum,v),default=0)))
    for a in sorted({r['arm'] for r in detail}):
        rr=[r for r in detail if r['arm']==a]
        stats[a]={k:sum(r[k] for r in rr) for k in ('count','top1_first','top1_styki','oracle_first','oracle_styki')}
    return dict(known_roots=len(ref),known_directions=sum(map(len,ref.values())),edge=edge,arms=stats,
                all_roots=len(pred),whole_pair_mutations=sum(r['whole_pair_mutations'] for r in pred.values())),detail

def write(p,x):
    p.write_text(json.dumps(x,indent=2)+'\n')

def main(repo,out):
    out.mkdir(exist_ok=True,parents=True)
    with np.load(repo/'tmp09h/peaks.npz') as z:y,s=z['y'][:,:,0],z['s'][:,:,0]
    with np.load(repo/'tmp09i/features.npz') as z:d,c=z['direction'],z['contour']
    x=ranking(s+.30*d+.42*c)
    e=wide_edges(x,y)
    old=load_edges(repo/'docs/S09i/joint.csv')
    assert set(e)==set(old)
    assert all(e[i][:5]==old[i] for i in old)
    pred=generate(e)
    write(out/'edges.json',e);write(out/'predictions.json',pred)
    (out/'frozen.sha256').write_text(''.join(hashlib.sha256((out/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in ('edges.json','predictions.json')))
    ref=reference(repo/'docs/S09h/directions.csv')
    summary,detail=evaluate(pred,e,ref)
    write(out/'results.json',summary)
    with (out/'details.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=detail[0]);w.writeheader();w.writerows(detail)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.repo,a.out)
