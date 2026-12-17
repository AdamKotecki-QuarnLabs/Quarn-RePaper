"""Count all known short and long contacts per source fragment without double counting."""
from eval_s09i import OUT, write, read, MODES, verify, Path, sys, check
def run(work):
    verify('frozen',work)
    links=[r for r in read(OUT.parent/'S09e/pairs.csv') if r['mode']=='combined']
    horizontal={(r['src'],r['dst']):r for r in read(OUT.parent/'S09h/directions.csv')}
    base=read(OUT.parent/'S09e/auto.csv')
    totals=[];pieces=[]
    for mode in MODES:
        ids=check(read(work/(mode+'.csv')),base)
        known=set();hit=[];first=0;number=[];vertical=0
        for r in links:
            i,j=r['src'],r['dst']
            known.add(i)
            f=ids.get((i,j))
            if not f:continue
            number.append((i,j))
            if (r['side'],r['turn'])!=(f['side'],f['turn']):continue
            if r['axis']=='X' and horizontal[i,j]['nearest_peak']!='1':continue
            hit.append((i,j))
            first+=int(f['rank']=='1')
            vertical+=int(r['axis']=='Y')
        assert len(known)==61 and len(links)==132 and vertical==11
        totals.append(dict(mode=mode,any_number=len({i for i,j in number}),any_match=len({i for i,j in hit}),
             hits=len(hit),short=vertical,first=first,distinct=len({frozenset(p) for p in hit})))
        for src in sorted(known,key=int):
            pieces.append(dict(mode=mode,src=src,known=sum(t['src']==src for t in links),
                numbers=sum(i==src for i,j in number),matched=sum(i==src for i,j in hit)))
    write(OUT/'coverage.csv',totals);write(OUT/'pieces.csv',pieces)
if __name__=='__main__':run(Path(sys.argv[1]))
