"""Compare sealed rankings with the partial S08l.2 key, after all variants finish."""
from rank_s09i import OUT,MODES,write,Path,sys
from edges_s09a import read
from collections import Counter
import hashlib

def verify(label,folder):
    for line in (OUT/(label+'.sha256')).read_text().splitlines():
        h,p=line.split()
        assert hashlib.sha256((folder/p).read_bytes()).hexdigest()==h,p

def check(pred,base):
    short=lambda data:[r for r in data if r['side'] in 'BT']
    assert short(pred)==short(base)
    chosen=[r for r in pred if int(r['rank'])]
    assert len(chosen)==len({(r['src'],r['dst']) for r in chosen})==189*5
    assert {(int(r['src']),int(r['rank'])) for r in chosen}=={(i,k) for i in range(1,190) for k in range(1,6)}
    return {(r['src'],r['dst']):r for r in chosen}

def evaluate(work,modes=MODES):
    base=read(OUT.parent/'S09e/auto.csv')
    data=read(OUT.parent/'S09h/directions.csv')
    def key(r):return r['src'],r['dst'],r['side'],r['turn']
    rows=[dict(src=r['src'],dst=r['dst'],side=r['side'],turn=r['turn'],ink=r['ink'],error=r['error']) for r in data]
    stats=[];detail=[];ids=[]
    for mode in modes:
        pred=read(work/(mode+'.csv'))
        byid=check(pred,base)
        opts={key(r):r for r in pred}
        same=[];side=set()
        for i,r in enumerate(data):
            f=opts.get(key(r))
            if f:
                assert int(f['lag'])==int(r['guess'])
                side.add(i)
            rows[i][mode]=int(f['rank']) if f else 0
            if (r['src'],r['dst']) in byid:same.append(i)
        def hits(name,tol=6):
            return {k for k,r in enumerate(rows) if r[name] and abs(float(r['error']))*.21<=tol+.0002}
        def pairs(h):return {i//2 for i in h}
        good=hits(mode);original=hits('base')
        if mode=='base':
            assert all(int(r['rank'])==rows[k]['base'] for k,r in enumerate(data))
        def count(g):return sum(data[i]['ink']==g for i in good)
        stats.append(dict(mode=mode,directions=len(good),pairs=len(pairs(good)),mutual=len(good)-len(pairs(good)),
            gain=len(good-original),loss=len(original-good),pairs_up=len(pairs(good)-pairs(original)),
            pairs_down=len(pairs(original)-pairs(good)),both=count('both'),none=count('none'),
            side=sum(data[i]['nearest_peak']=='1' for i in side),id_only=len(same),id_pairs=len(pairs(same)),
            tight=len(hits(mode,3)),loose=len(hits(mode,9))))
        ids.append(set(same))
    for k in range(39):
        f,b=rows[2*k:2*k+2]
        detail.append(dict(a=f['src'],b=f['dst'],ink=f['ink'],aligned=int(data[2*k]['nearest_peak']=='1'),
             **{mode:sum(r[mode]>0 and abs(float(r['error']))*.21<=6+.0002 for r in (f,b)) for mode in modes}))
    return stats,rows,detail

def run(work):
    verify('pre',OUT.parents[1]);verify('frozen',work)
    stats,rows,detail=evaluate(work)
    write(OUT/'metrics.csv',stats);write(OUT/'directions.csv',rows);write(OUT/'pairs.csv',detail)
if __name__=='__main__':run(Path(sys.argv[1]))
