"""Read partial reference only after immutable search outputs exist."""
from beam_s09m import *
from context_s09e import write
def evaluate(folder,work):
    out=ROOT/'S09m'
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h,f
    ref=[r for r in read(ROOT/'S09e/pairs.csv') if r['mode']=='combined']
    key={(r['axis'],int(r['src']),int(r['dst']),r['side'],int(r['turn'])) for r in ref}
    horiz={(int(r['src']),int(r['dst'])):r for r in read(ROOT/'S09h/directions.csv')}
    img=images(folder);rows=read(ROOT/'S09i/joint.csv')
    def score(b,layout):
        st=tuple(tuple(r) for r in layout['state']);coords={a:(x,y) for a,x,y in st};hits=set();nx=ny=0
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
    summary=[];details=[]
    for arm,(width,h,repair,size) in ARMS.items():
        b=Search(img,pool(rows,size),h);data=load(work/f'{arm}.json')
        top=set();allhits=set();top3=set();summ=defaultdict(int)
        for r in data:
            layouts=r['history'][-1];hits,nx,ny=score(b,layouts[0])
            ah=set().union(*(score(b,l)[0] for l in layouts))
            a3=set().union(*(score(b,l)[0] for l in layouts[:3]))
            top|=hits;allhits|=ah;top3|=a3
            summ['known_instances']+=len(hits);summ['known_top3_instances']+=len(a3);summ['X']+=nx;summ['Y']+=ny
            summ['without_X']+=nx==0;summ['reach5']+=len(layouts[0]['state'])==5
            summ['calls']+=r['calls'];summ['unique']+=r['unique'];summ['seconds']+=r['seconds']
            summ['repairs']+=len(r['moves']);summ['accepted_moves']+=sum(m['selected'] for m in r['moves'])
            summ['seeds_with_repair']+=any(m['selected'] for m in r['moves'])
            details.append(dict(arm=arm,seed=r['seed']+1,known=len(hits),top3_known=len(a3),X=nx,Y=ny,pairs=';'.join(f'{a}-{c}' for a,c in sorted(hits))))
        summary.append(dict(arm=arm,known_distinct=len(top),known_any_beam=len(allhits),known_top3_distinct=len(top3),**summ))
    write(out/'metrics.csv',summary);write(out/'seeds.csv',details);print(*summary,sep='\n')
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
