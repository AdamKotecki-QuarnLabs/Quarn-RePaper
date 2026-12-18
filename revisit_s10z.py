"""Reopen frozen physical candidate families on reciprocal seam evidence."""
import argparse,csv,hashlib,json
from pathlib import Path
from context_s09e import images
from loop_s10x import reference,assess

def inverse_lag(i,j,l,h):
    return l+h[j]-h[i]

def reciprocal(i,j,l,e,h):
    expected=inverse_lag(i,j,l,h)
    for k,y,s,r in e.get(j^1,[])[:3]:
        if k==(i^1) and abs(y-expected)<=12:return True
    return False

def evidence(chain,e,h):
    a,b,c=chain['ids'];l,m=chain['lags']
    return reciprocal(a,b,l,e,h),reciprocal(b,c,m,e,h)

def select(opts,ev,gate,limit=None):
    if not opts:return dict(visited=0,passed=[],chosen=None,active=[],fallback=None)
    def good(k):return ev[k][0] and (gate==1 or ev[k][1])
    stops=[limit] if limit else list(range(3,len(opts)+3,3))
    n=0;p=[]
    for stop in stops:
        n=min(stop,len(opts));p=[i for i in range(n) if good(i)]
        if p or n==len(opts):break
    chosen=p[0] if p else None
    active=[]
    for k in [0]+p+list(range(n-1,-1,-1)):
        if k not in active:active.append(k)
        if len(active)==3:break
    return dict(visited=n,passed=p,chosen=chosen,active=active,fallback=chosen if chosen is not None else 0)

def generate(f,e,h):
    out={}
    for i,opts in f.items():
        ev=[evidence(c,e,h) for c in opts]
        out[i]=dict(evidence=ev,variants={f'g{g}_{name}':select(opts,ev,g,lim)
             for g in (1,2) for name,lim in [('fixed3',3),('fixed6',6),('fixed12',12),('adaptive',None)]})
    return out

def evaluate(f,p,ref):
    stats={};detail=[]
    for i,rr in p.items():
        opts=f[i];root=int(i);known=root in ref
        for arm,v in rr['variants'].items():
            c=v['chosen'];fallback=v['fallback']
            hit=lambda k:assess(opts[k],ref) if k is not None else [0,0]
            a=hit(c);b=hit(fallback)
            oracle=lambda ks:max((hit(k)[0] for k in ks),default=0)
            row=dict(root=root,known=int(known),arm=arm,visited=v['visited'],reopened=int(v['visited']>3),
                proposed=int(c is not None),first=a[0],styki=sum(a),fallback_first=b[0],fallback_styki=sum(b),
                active_first=oracle(v['active']),visited_first=oracle(range(v['visited'])),geometry_first=hit(0)[0],
                lost_first=int(hit(0)[0] and not b[0]),gained_first=int(b[0] and not hit(0)[0]))
            detail.append(row)
    for arm in sorted({r['arm'] for r in detail}):
        rows=[r for r in detail if r['arm']==arm];known=[r for r in rows if r['known']]
        stats[arm]={'all':{k:sum(r[k] for r in rows) for k in ('visited','reopened','proposed')},
                    'known':{k:sum(r[k] for r in known) for k in ('visited','reopened','proposed','first','styki','fallback_first','fallback_styki','active_first','visited_first','geometry_first','lost_first','gained_first')}}
    return dict(roots=len(p),known_roots=len(ref),arms=stats),detail

def write(path,obj):
    path.write_text(json.dumps(obj,indent=2)+'\n')

def main(repo,source,out):
    out.mkdir(exist_ok=True,parents=True)
    for n in ('frozen.sha256','family.sha256'):
        for line in (source/n).read_text().splitlines():
            h,f=line.split();assert hashlib.sha256((source/f).read_bytes()).hexdigest()==h,f
    e={int(i):v for i,v in json.loads((source/'edges.json').read_text()).items()}
    f=json.loads((source/'family.json').read_text());h=[len(im) for im in images(repo/'workL2')]
    assert len(h)==378 and all(h[i]==h[i^1] for i in range(len(h)))
    p=generate(f,e,h);write(out/'predictions.json',p);write(out/'heights.json',h)
    (out/'frozen.sha256').write_text(''.join(hashlib.sha256((out/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in ('predictions.json','heights.json')))
    ref=reference(repo/'docs/S09h/directions.csv')
    s,rows=evaluate(f,p,ref);write(out/'results.json',s)
    with (out/'details.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(s,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('source',type=Path);a.add_argument('out',type=Path);p=a.parse_args();main(p.repo,p.source,p.out)
