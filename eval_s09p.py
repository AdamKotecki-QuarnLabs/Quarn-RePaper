"""Partial-key evaluation after frozen choices."""
from matched_s09p import *
from eval_s09o import decision,validate
from context_s09e import write
from collections import Counter
import hashlib
def evaluate(folder,work):
    out=ROOT/'S09p'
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
    details=[];summary=[];roots=[];main={v['case']:(tag,v) for tag,v in m.items() if v['mode']=='main'}
    choices={arm:load(work/f'{arm}_judgments.json') for arm in ('full','masked')}
    for a in choices.values():validate(a,m)
    for i,r in enumerate(cases):
        tag,v=main[i];top,alt=score(r['top']),score(r['alt']);picks={'rank':'top','line':'alt' if r['alt_line']<r['top_line'] else 'top','random':v['random_pick']}
        for arm,answers in choices.items():
            d=decision(answers[tag]['choice'],v['reverse']);picks[arm]=d
        row=dict(seed=r['seed']+1,rank_top=r['rank_top'],rank_alt=r['rank_alt'],top_X=r['top_X'],top_line=r['top_line'],alt_line=r['alt_line'],top_ink=r['top_ink'],alt_ink=r['alt_ink'],top_known=len(top),alt_known=len(alt),top_pairs=';'.join(f'{a}-{c}' for a,c in sorted(top)),alt_pairs=';'.join(f'{a}-{c}' for a,c in sorted(alt)))
        for arm,d in picks.items():
            row.update({arm+'_pick':d,arm+'_known':len(alt if d=='alt' else top)})
        roots.append(row)
    for arm in ('rank','line','random','full','masked'):
        t=Counter();base=set();selected=set();pool=set();main_dec={}
        for i,r in enumerate(cases):
            tag,v=main[i];row=roots[i];d=row[arm+'_pick'];top,alt=score(r['top']),score(r['alt']);p=alt if d=='alt' else top
            base|=top;selected|=p;pool|=top|alt;main_dec[i]=d
            t.update(dict(main=1,decisive=int(d!='T'),switch=int(d=='alt'),baseline=len(top),picked=len(p),oracle=max(len(top),len(alt)),better=int(len(p)>len(top)),worse=int(len(p)<len(top)),different=int(len(top)!=len(alt)),informative_best=int(len(top)!=len(alt) and len(p)==max(len(top),len(alt)))))
        if arm in choices:
            answers=choices[arm]
            for tag,v in m.items():
                a=answers[tag];d=decision(a['choice'],v['reverse']);r=cases[v['case']]
                details.append(dict(arm=arm,panel=tag,seed=r['seed']+1,kind=v['mode'],choice=a['choice'],decision=d,evidence=a['evidence'],reason=a['reason']))
                if v['mode']=='main':t['evidence_'+a['evidence']]+=1
                if v['mode']=='same':t.update(dict(identical=1,identical_correct=int(d=='T')))
                if v['mode']=='swap':t.update(dict(swaps=1,swap_consistent=int(d==main_dec[v['case']])))
        summary.append(dict(arm=arm,**{k:t[k] for k in ('main','decisive','switch','baseline','picked','oracle','better','worse','different','informative_best','evidence_text','evidence_stroke','evidence_line','evidence_shape','evidence_none','identical','identical_correct','swaps','swap_consistent')},baseline_distinct=len(base),picked_distinct=len(selected),pool_distinct=len(pool)))
    write(out/'metrics.csv',summary);write(out/'decisions.csv',details);write(out/'roots.csv',roots)
    print(*summary,sep='\n');print('random expectation',sum((r['top_known']+r['alt_known'])/2 for r in roots),'full vs masked disagreements',sum(r['full_pick']!=r['masked_pick'] for r in roots))
if __name__=='__main__':evaluate(*map(Path,sys.argv[1:]))
