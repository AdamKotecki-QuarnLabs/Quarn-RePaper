"""Partial-key evaluation after the blind pilot is frozen."""
from beam_s09n import *
from collections import defaultdict,Counter
from context_s09e import write
import hashlib
def evaluate(folder,work):
    out=ROOT/'S09n'
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h,f
    ref=[r for r in read(ROOT/'S09e/pairs.csv') if r['mode']=='combined']
    key={(r['axis'],int(r['src']),int(r['dst']),r['side'],int(r['turn'])) for r in ref}
    horiz={(int(r['src']),int(r['dst'])):r for r in read(ROOT/'S09h/directions.csv')}
    b=engine(folder);img=b.img
    def score(layout):
        st=state(layout);coords={a:(x,y) for a,x,y in st};hits=set();nx=ny=0
        for a,c,axis,*_ in b.contacts(st):
            nx+=axis=='X';ny+=axis=='Y'
            for i,j in [(a,c),(c,a)]:
                x,y=coords[i];u,v=coords[j];forward=(u>x) if axis=='X' else (v>y)
                side=('RL' if axis=='X' else 'BT')[(i if forward else i^1)%2]
                k=(axis,i//2+1,j//2+1,side,i%2^j%2)
                lag=v-y if forward else y-v+len(img[i])-len(img[j])
                if k in key and (axis=='Y' or abs(lag-float(horiz[k[1],k[2]]['reference']))*.21<=6.0002):
                    hits.add(tuple(sorted((i//2+1,j//2+1))))
        return hits,nx,ny
    details=[];summary=[];judges=[];seeds=load(work/'seeds.json')
    for n in STAGES:
        picked=load(work/f'chosen{n}.json');trace=load(work/f'trace{n}.json');audit=load(work/f'audit{n}.json');cases=load(work/f'candidates{n}.json')
        for arm in ARMS:
            t=defaultdict(int);top=set();beam=set()
            for k in seeds:
                name=f'{k}:{arm}';rs=picked[name];hits,nx,ny=score(rs[0])
                allhits=set().union(*(score(r)[0] for r in rs));top|=hits;beam|=allhits
                t['known_instances']+=len(hits);t['beam_instances']+=len(allhits);t['X']+=nx;t['Y']+=ny;t['pieces']+=len(rs[0]['state']);t['calls']+=trace[name]['calls'];t['unique']+=trace[name]['unique']
                options=cases[name];candidates_hits=set().union(*(score(r)[0] for r in options));t['candidate_instances']+=len(candidates_hits)
                t['changed_top1']+=state(rs[0])!=state(options[0]);t['changed_beam']+={state(r) for r in rs}!={state(r) for r in options[:3]}
                for r in audit.get(name,[]):
                    yes,_,_=score(r)
                    judges.append(dict(stage=n,arm=arm,seed=k+1,judge=r['judge'],known=len(yes),selected=state(r) in {state(x) for x in rs}))
                details.append(dict(stage=n,arm=arm,seed=k+1,pieces=len(rs[0]['state']),known=len(hits),beam_known=len(allhits),candidate_known=len(candidates_hits),X=nx,Y=ny,pairs=';'.join(f'{a}-{c}' for a,c in sorted(hits))))
            summary.append(dict(stage=n,arm=arm,known_distinct=len(top),beam_distinct=len(beam),**t))
    write(out/'metrics.csv',summary);write(out/'seeds.csv',details);write(out/'judgments.csv',judges)
    print(*summary,sep='\n');print('judgments',Counter(r['judge'] for r in judges))
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
