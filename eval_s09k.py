"""Evaluate frozen blind lists against the approximate reference."""
from pathlib import Path
import hashlib,sys
from edges_s09a import read
from context_s09e import write
from eval_s09i import check
OUT=Path(__file__).parent/'docs/S09k'
MODES=('baseline','geometry','no_geometry','permuted')
def verify(work):
    for line in (OUT/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h
def evaluate(work):
    verify(work)
    doc=OUT.parent
    base=read(doc/'S09e/auto.csv')
    ref=[r for r in read(doc/'S09e/pairs.csv') if r['mode']=='combined']
    horizontal={(r['src'],r['dst']):r for r in read(doc/'S09h/directions.csv')}
    assert len(ref)==132 and len(horizontal)==78
    results=[];detail=[];hitsets={}
    for mode in MODES:
        pred=read(work/(mode+'.csv'));by=check(pred,base)
        hits=set();long=set();number=set();numbers_long=set()
        for r in ref:
            key=r['src'],r['dst'];f=by.get(key)
            identity=bool(f);side=bool(f and (f['side'],f['turn'])==(r['side'],r['turn']))
            aligned=r['axis']=='Y' or horizontal[key]['nearest_peak']=='1'
            hit=side and aligned
            if identity:number.add(key)
            if identity and r['axis']=='X':numbers_long.add(key)
            if hit:hits.add(key)
            if hit and r['axis']=='X':long.add(key)
            if side and r['axis']=='X':assert f['lag']==horizontal[key]['guess']
            detail.append(dict(mode=mode,axis=r['axis'],src=r['src'],dst=r['dst'],id=int(identity),rank=f['rank'] if f else 0,side_turn=int(side),aligned=int(aligned),hit=int(hit)))
        hitsets[mode]=long
        pairs=lambda s:{frozenset(k) for k in s}
        results.append(dict(mode=mode,id_directions=len(numbers_long),id_pairs=len(pairs(numbers_long)),long_directions=len(long),long_pairs=len(pairs(long)),
            mutual=len(long)-len(pairs(long)),short_directions=len(hits-long),all_directions=len(hits),all_pairs=len(pairs(hits)),pieces=len({a for a,b in hits}),gain=len(long-hitsets['baseline']),loss=len(hitsets['baseline']-long)))
    assert results[0]['long_directions']==23 and results[0]['long_pairs']==13 and results[0]['all_directions']==34
    write(OUT/'metrics.csv',results);write(OUT/'directions.csv',detail)
    print(*results,sep='\n')
if __name__=='__main__':evaluate(Path(sys.argv[1]))
