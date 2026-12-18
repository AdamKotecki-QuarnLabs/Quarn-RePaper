"""Partial-key evaluation; only after frozen judgments."""
from contrast_s09o import *
from collections import Counter
import hashlib
from context_s09e import write
def decision(p,rev):
    if p=='T':return 'T'
    return 'top' if (p=='A')!=bool(rev) else 'alt'
def validate(scores,m):
    assert set(scores)==set(m)
    for r in scores.values():
        assert r['choice'] in ('A','B','T')
        assert r['evidence'] in ('text','stroke','line','shape','none')
        assert isinstance(r['reason'],str) and r['reason']
def evaluate(folder,work):
    out=ROOT/'S09o'
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((work/f).read_bytes()).hexdigest()==h,f
    cases=load(work/'cases.json');m=load(work/'mapping.json')
    b=engine(folder);img=b.img
    ref=[r for r in read(ROOT/'S09e/pairs.csv') if r['mode']=='combined']
    key={(r['axis'],int(r['src']),int(r['dst']),r['side'],int(r['turn'])) for r in ref}
    horiz={(int(r['src']),int(r['dst'])):r for r in read(ROOT/'S09h/directions.csv')}
    def score(row):
        st=state(row);coords={a:(x,y) for a,x,y in st};hits=set()
        for a,c,axis,*_ in b.contacts(st):
            for i,j in [(a,c),(c,a)]:
                x,y=coords[i];u,v=coords[j];forward=(u>x) if axis=='X' else (v>y)
                side=('RL' if axis=='X' else 'BT')[(i if forward else i^1)%2]
                k=(axis,i//2+1,j//2+1,side,i%2^j%2)
                lag=v-y if forward else y-v+len(img[i])-len(img[j])
                if k in key and (axis=='Y' or abs(lag-float(horiz[k[1],k[2]]['reference']))*.21<=6.0002):
                    hits.add(tuple(sorted((i//2+1,j//2+1))))
        return hits
    details=[];summary=[];mainrows=[]
    for arm in ('global','contrast'):
        answers=load(work/f'{arm}_judgments.json');validate(answers,m)
        ct=Counter();base=set();selected=set();oracle=set();main_dec={}
        for tag,v in m.items():
            r=answers[tag];case=cases[v['case']];d=decision(r['choice'],v['reverse'])
            top,alt=score(case['top']),score(case['alt']);p=alt if d=='alt' else top
            details.append(dict(arm=arm,panel=tag,seed=case['seed']+1,kind=v['mode'],choice=r['choice'],decision=d,evidence=r['evidence'],reason=r['reason'],top_known=len(top),alt_known=len(alt),picked_known=len(p)))
            if v['mode']=='main':
                base|=top;selected|=p;oracle|=top|alt;main_dec[v['case']]=d
                ct.update(dict(main=1,decisive=int(d!='T'),switch=int(d=='alt'),baseline=len(top),picked=len(p),oracle=max(len(top),len(alt)),better=int(len(p)>len(top)),worse=int(len(p)<len(top)),different=int(len(top)!=len(alt)),evidence_text=int(r['evidence']=='text'),evidence_stroke=int(r['evidence']=='stroke'),evidence_line=int(r['evidence']=='line'),evidence_shape=int(r['evidence']=='shape'),evidence_none=int(r['evidence']=='none')))
                mainrows.append(dict(arm=arm,seed=case['seed']+1,rank=case['rank'],choice=d,top_known=len(top),alt_known=len(alt),picked_known=len(p),gain=len(p)-len(top)))
            elif v['mode']=='same':ct.update(dict(identical=1,identical_correct=int(d=='T')))
        for tag,v in m.items():
            if v['mode']=='swap':
                d=decision(answers[tag]['choice'],v['reverse'])
                ct.update(dict(swaps=1,swap_consistent=int(d==main_dec[v['case']]),swap_both_decisive=int(d!='T' and main_dec[v['case']]!='T')))
        summary.append(dict(arm=arm,**ct,baseline_distinct=len(base),picked_distinct=len(selected),pool_distinct=len(oracle)))
    write(out/'metrics.csv',summary);write(out/'decisions.csv',details);write(out/'roots.csv',mainrows)
    print(*summary,sep='\n')
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
