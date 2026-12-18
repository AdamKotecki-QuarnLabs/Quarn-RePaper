"""Evaluation only after all blind decisions are frozen."""
import sys,hashlib
from pathlib import Path
from collections import defaultdict
from beam_s09l import engine,load
from context_s09e import write
from edges_s09a import read
OUT=Path(__file__).parent/'docs/S09l'
def verify(work):
    for line in (OUT/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h,f
def evaluate(folder,work):
    verify(work);b=engine(folder)
    ref=[r for r in read(OUT.parent/'S09e/pairs.csv') if r['mode']=='combined']
    key={(r['axis'],int(r['src']),int(r['dst']),r['side'],int(r['turn'])) for r in ref}
    horiz={(int(r['src']),int(r['dst'])):r for r in read(OUT.parent/'S09h/directions.csv')}
    seeds=load(work/'seeds.json');geo=load(work/'geometry.json')
    def edge(a,b,axis,x,y,u,v):
        forward=(u>x) if axis=='X' else (v>y)
        i=a if forward else a^1
        side=('RL' if axis=='X' else 'BT')[i%2]
        turn=a%2^b%2
        lag=v-y if forward else y-v+len(engine_.img[a])-len(engine_.img[b])
        return (axis,a//2+1,b//2+1,side,turn),lag
    engine_=b
    def score(layout):
        st=tuple(tuple(r) for r in layout['state']);coords={a:(x,y) for a,x,y in st};pairs=[]
        for a,c,axis,w,dx,dy in b.contacts(st):
            x,y=coords[a];u,v=coords[c]
            k,t=edge(a,c,axis,x,y,u,v)
            correct=k in key and (axis=='Y' or abs(t-float(horiz[k[1],k[2]]['reference']))*.21<=6.0002)
            # For fixed coordinates both directed descriptions should agree within tolerance; use either.
            kk,tt=edge(c,a,axis,u,v,x,y)
            correct2=kk in key and (axis=='Y' or abs(tt-float(horiz[kk[1],kk[2]]['reference']))*.21<=6.0002)
            pairs.append((tuple(sorted((a//2+1,c//2+1))),bool(correct or correct2)))
        return pairs
    details=[];summary=[]
    terminals=load(work/'chosen5.json') if (work/'chosen5.json').exists() else {}
    for scope in ('all','pilot'):
        groups=[]
        for width in (1,3):
            groups.append((f'geo{width}',[(r['seed'],r['history'][-1]) for r in geo if r['beam']==width and (scope=='all' or r['seed'] in seeds)]))
            if scope=='pilot' and terminals:
                groups.append((f'terra{width}',[(k,terminals[f'{k}:{width}']) for k in seeds]))
        for mode,group in groups:
            hits=set();allpairs=set();anyhit=0;total=0;anyall=set();known_counts=0;pieces=0;full=0
            for seed,layouts in group:
                best=layouts[0];ps=score(best);yes={p for p,v in ps if v};allp={p for p,v in ps}
                allhits={p for layout in layouts for p,v in score(layout) if v}
                hits|=yes;allpairs|=allp;anyall|=allhits;anyhit+=bool(yes);total+=len(allp);known_counts+=len(yes);pieces+=len(best['state']);full+=len(best['state'])==5
                details.append(dict(scope=scope,mode=mode,seed=seed+1,pieces=len(best['state']),contacts=len(allp),known=len(yes),beam_known=len(allhits),pairs=';'.join(f'{a}-{b}' for a,b in sorted(yes))))
            summary.append(dict(scope=scope,mode=mode,seeds=len(group),reach5=full,pieces=pieces,contact_instances=total,known_instances=known_counts,known_distinct=len(hits),known_any_beam=len(anyall),seeds_with_known=anyhit,distinct_proposed=len(allpairs)))
    write(OUT/'metrics.csv',summary);write(OUT/'seeds.csv',details);print(*summary,sep='\n')
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
