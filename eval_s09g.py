"""Reopen the fixed S09f key only after locking blind rankings."""
from rank_s09g import OUT,bank,strips,take,neural,list5,write
from pathlib import Path
from edges_s09a import read
import numpy as np
import sys,hashlib
BASE=OUT.parent/'S09f'
MODES=('baseline','lines','border','cnn')
def verify():
    for name in ('pre','frozen'):
        for line in (OUT/(name+'.sha256')).read_text().splitlines():
            h,f=line.split()
            assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h
    assert (OUT/'baseline.csv').read_bytes()==(BASE/'strips.csv').read_bytes()

def key():
    pos={int(r['src']):r for r in read(BASE/'skew_positions.csv') if int(r['ok'])}
    queries=[{k:int(v) if k!='side' else v for k,v in r.items()} for r in read(BASE/'skew_pairs.csv')]
    assert len(queries)==36 and len(pos)==23
    return pos,queries

def vertex(r):
    i=(r['src']-1)*2+int(r['side']=='L')
    return i,(r['dst']-1)*2+((i%2)^r['turn'])

def geometry(pos,imgs):
    n=len(imgs)
    # Map top of each oriented image to a common vertical frame. Two
    # candidates are comparable if both are upright or both are reversed.
    y=np.zeros(n);group=np.full(n,-1)
    for k,r in pos.items():
        i=2*(k-1)+int(r['flip'])
        group[i]=0;group[i^1]=1
        y[i]=float(r['dy'])
        y[i^1]=-y[i]-len(imgs[i])
    valid=(group[:,None]==group[None,:])&(group[:,None]>=0)
    return valid,np.where(valid,y[None,:]-y[:,None],0.)

def describe(mode,scope,pred,lag,ref,queries):
    lookup={(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):r for r in pred}
    items=[]
    for q in queries:
        i,j=vertex(q)
        r=lookup.get((q['src'],q['dst'],q['side'],q['turn']),{})
        error=round(float(lag[i,j]-ref[i,j]),2)
        items.append(dict(mode=mode,scope=scope,left=q['left'],right=q['right'],src=q['src'],dst=q['dst'],
            side=q['side'],turn=q['turn'],lag=int(lag[i,j]),reference=ref[i,j],error=error,
            rank=int(r.get('rank',0)),side_rank=int(r.get('side_rank',0))))
    return items

def summarize(items):
    hit=[t for t in items if t['rank']]
    good=[t for t in items if abs(t['error'])<=3]
    align=[t for t in hit if abs(t['error'])<=3]
    combos={(t['left'],t['right']) for t in hit}
    return dict(mode=items[0]['mode'],scope=items[0]['scope'],n=len(items),
         first=sum(t['rank']==1 for t in hit),five=len(hit),side_five=sum(t['side_rank']>0 for t in items),
         pairs=len(combos),both=len(hit)-len(combos),aligned1=sum(abs(t['error'])<=1 for t in items),
         aligned3=len(good),aligned5=sum(abs(t['error'])<=5 for t in items),
         median_error=np.median([abs(t['error']) for t in items]),five_aligned=len(align),
         missed_aligned=len(good)-len(align),missed_unaligned=len(items)-len(good)-len(hit)+len(align))

def evaluate(folder,work,weights):
    verify()
    pos,q=key()
    imgs=bank(strips(folder/'test.png'))
    valid,ref=geometry(pos,imgs)
    assert all(valid[vertex(r)] for r in q)
    d=np.rint(ref).astype(int)
    with np.load(work/'evidence.npz') as v:
        edge,border=v['edge'],v['border']
    with np.load(OUT/'blind.npz') as z:
        blind={k:(z[k+'_score'],z[k+'_lag']) for k in MODES}
    data=[];metrics=[]
    def record(*args):
        items=describe(*args,ref,q)
        metrics.append(summarize(items));data.extend(items)
    for k,(s,t) in blind.items():
        record(k,'blind30',read(OUT/(k+'.csv')),t)
    diagnostic={**blind,'ref_edge':(take(edge,d),d),'ref_border':(take(border,d),d),'ref_cnn':(neural(imgs,d,weights),d)}
    for k,(s,t) in diagnostic.items():
        opts=list5(np.where(valid,s,-np.inf),t)
        assert len({r['src'] for r in opts})==23
        record(k,'known23',opts,t)
    write(OUT/'metrics.csv',metrics);write(OUT/'pairs.csv',data)
    comparisons=[]
    for scope,a,b in [('blind30','baseline','lines'),('blind30','lines','cnn'),('blind30','baseline','cnn'),
        ('known23','baseline','ref_edge'),('known23','lines','ref_edge'),('known23','ref_edge','ref_cnn')]:
        def hits(k):return {(r['src'],r['dst']) for r in data if r['mode']==k and r['scope']==scope and r['rank']}
        aa,bb=hits(a),hits(b)
        comparisons.append(dict(scope=scope,before=a,after=b,won=len(bb-aa),lost=len(aa-bb),kept=len(aa&bb),neither=36-len(aa|bb)))
    write(OUT/'changes.csv',comparisons)
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
