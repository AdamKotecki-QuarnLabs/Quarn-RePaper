"""Score frozen hypotheses, only now accessing the partial reference."""
from pathlib import Path
import sys,hashlib
import numpy as np
from rank_s09j import MODES
from eval_s09i import check
from edges_s09a import read
from context_s09e import write
OUT=Path(__file__).parent/'docs/S09j'
def verify(work):
    for line in (OUT/'frozen.sha256').read_text().splitlines():
        h,f=line.split(); assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h,f
def evaluate(work):
    verify(work)
    doc=OUT.parent
    ref=read(doc/'S09h/directions.csv')
    base=read(doc/'S09e/auto.csv')
    with np.load(work/'matrices.npz') as z: shifts=z['shifts'];old=z['old']; values=z['values']
    variants={'S09e':(base,old),'S09i':(read(doc/'S09i/joint.csv'),old),
              'fixed_no_line':(read(work/'fixed_no_line.csv'),old)}
    variants.update({m:(read(work/(m+'.csv')),shifts[k]) for k,m in enumerate(MODES)})
    stats=[];detail=[]; hits_by_mode={}
    for mode,(pred,t) in variants.items():
        byid=check(pred,base); good=set(); ids=set(); align=set(); tight=set(); loose=set()
        for k,r in enumerate(ref):
            i=(int(r['src'])-1)*2+int(r['side']=='L')
            j=(int(r['dst'])-1)*2+(i%2^int(r['turn']))
            lag=int(t[i,j]); error=abs(lag-float(r['reference']))*.21 if lag!=999 else float('inf')
            f=byid.get((r['src'],r['dst']))
            same=bool(f and f['side']==r['side'] and f['turn']==r['turn'])
            if same: assert int(f['lag'])==lag
            if f:ids.add(k)
            if error<=6.0002:align.add(k)
            if same and error<=6.0002:good.add(k)
            if same and error<=3.0002:tight.add(k)
            if same and error<=9.0002:loose.add(k)
            detail.append(dict(mode=mode,src=r['src'],dst=r['dst'],side=r['side'],turn=r['turn'],ink=r['ink'],ref=r['reference'],lag=lag,error=round(error,3),id=int(bool(f)),rank=int(f['rank']) if same else 0,hit=int(k in good)))
        pair=lambda s:{k//2 for k in s}
        hits_by_mode[mode]=good
        stats.append(dict(mode=mode,aligned=len(align),aligned_pairs=len(pair(align)),ids=len(ids),id_pairs=len(pair(ids)),hits=len(good),pairs=len(pair(good)),mutual=len(good)-len(pair(good)),tight=len(tight),loose=len(loose),gain=0,loss=0))
    baseline=hits_by_mode['S09i']
    for row in stats:
        good=hits_by_mode[row['mode']]
        row.update(gain=len(good-baseline),loss=len(baseline-good))
    assert stats[0]['hits']==17 and stats[1]['hits']==23
    write(OUT/'metrics.csv',stats);write(OUT/'directions.csv',detail)
    print(*stats,sep='\n')
if __name__=='__main__':evaluate(Path(sys.argv[1]))
