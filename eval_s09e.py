"""Score frozen blind lists. All reference access is restricted to this stage."""
import numpy as np
from pathlib import Path
from collections import Counter
import hashlib
from context_s09e import OUT,write
from null_s09e import pack
from edges_s09a import read
from score_s09c2 import physical
ROOT=OUT.parents[1]

def verify():
    for file in ('pre','lists','extra_pre','guard','color','check_pre','check','pitch_pre','auto','sensitivity_pre','sensitivity'):
        for line in (OUT/(file+'.sha256')).read_text().splitlines():
            h,p=line.split()
            assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h

def unpack(path):
    opts=read(path);return pack([{k:int(v) if k in ('src','dst','turn','side_rank','rank') else v for k,v in r.items()} for r in opts],189)
def ranks(arr,i,j,side,turn):
    row=arr[i-1,'RLBT'.index(side)]
    for k,(dst,rot,rank) in enumerate(row):
        if dst==j and rot==turn:return int(rank),k+1
    return 0,0
def assess():
    verify()
    keys=read(OUT.parent/'S09c2/a_key.csv')
    by={r['region']:int(r['label']) for r in keys}
    old={frozenset([by[a],by[b]]) for a,b in [('R064','R156'),('R015','R091')]}
    sign,target,xy=physical(keys)
    horizontal={(i,j) for axis,i,j in target if axis=='X'}
    vertical={(i,j) for axis,i,j in target if axis=='Y'}
    squares=[(a,b,c,d) for a,b in vertical for c,d in vertical if (a,c) in horizontal and (b,d) in horizontal]
    print('squares',squares)
    triples=[(a,b,c) for a,b in vertical for c in sign if ((a,c) in horizontal and (b,c) in horizontal) or ((c,a) in horizontal and (c,b) in horizontal)]
    print('bridges',triples)
    seq=[];metrics=[];controls=[]
    def evaluate(arr,mode):
        rows=[]
        for axis,a,b in sorted(target):
            for i,j,back in ((a,b,0),(b,a,1)):
                side=('RL' if axis=='X' else 'BT')[sign[i]^back]
                turn=sign[i]^sign[j]
                q=(i,j,side,turn)
                r,s=ranks(arr,*q);r0,s0=ranks(base,*q)
                rows.append(dict(mode=mode,axis=axis,a=a,b=b,src=i,dst=j,side=side,turn=turn,
                    old=int(frozenset((i,j)) in old),rank=r,side_rank=s,prior=r0,prior_side=s0))
        return rows
    base=unpack(OUT.parent/'S09d/soft.csv')
    for mode in ('base','fixed','wide','bridge','guard','color','combined','pitch121','no_rule','mask'):
        arr=base if mode=='base' else unpack(OUT/(mode+'.csv'))
        pred=evaluate(arr,mode);seq.extend(pred)
        for group in ('X','Y','XY','Y_new'):
            sample=[r for r in pred if r['axis'] in group and (group!='Y_new' or not r['old'])]
            for k,ref in [('rank','prior'),('side_rank','prior_side')]:
                tally=Counter((r['a'],r['b']) for r in sample if r[k])
                metrics.append(dict(mode=mode,group=group,limit=k,n=len(sample),
                    first=sum(r[k]==1 for r in sample),five=sum(tally.values()),
                    distinct=len(tally),both=sum(t==2 for t in tally.values()),
                    won=sum(bool(r[k]) and not r[ref] for r in sample),
                    lost=sum(bool(r[ref]) and not r[k] for r in sample)))
    for name in ('null','guard_null','combined_null'):
      for i,arr in enumerate(np.load(OUT/(name+'.npz'))['lists']):
        sub=evaluate(arr,'null')
        controls.append(dict(mode=name,replicate=i+1,**{a+'_'+k:sum(r[k]>0 for r in sub if r['axis']==a)
              for a in ('X','Y') for k in ('rank','side_rank')}))
    sense=[]
    with np.load(OUT/'sensitivity.npz') as data:
        for period,freq,arr in zip(data['pitches'],data['counts'],data['lists']):
            results=evaluate(arr,'pitch')
            sense.append(dict(pitch=period,halves=freq,**{a+'_'+k:sum(r[k]>0 for r in results if r['axis']==a)
              for a in ('X','Y') for k in ('rank','side_rank')}))
    write(OUT/'sensitivity.csv',sense)
    # Explain which lateral contacts provided the extra support.
    ev=read(OUT/'combined_evidence.csv')
    audit=[]
    for r in seq:
        if r['mode']!='combined' or r['axis']!='Y' or not r['rank']:continue
        row=next(q for q in seq if q['mode']=='color' and q['src']==r['src'] and q['dst']==r['dst'])
        i=2*(r['src']-1)+int(r['side']=='T')
        j=2*(r['dst']-1)+(i%2^1^r['turn'])
        for q in ev:
            if (int(q['a']),int(q['b']))!=(i,j):continue
            u,v=int(q['c']),int(q['d'])
            right=int(q['side'])>0
            flip=i%2^sign[r['src']]
            a,b,c,d=i//2+1,j//2+1,u//2+1,v//2+1
            if flip:a,b,c,d=b,a,d,c
            if flip==right:a,b,c,d=c,d,a,b
            good=(a,b,c,d) in squares and (u%2^flip)==sign.get(u//2+1) and (v%2^flip)==sign.get(v//2+1)
            audit.append(dict(src=r['src'],dst=r['dst'],before=row['rank'],after=r['rank'],
                         left_top=a,left_bottom=b,right_top=c,right_bottom=d,confirmed=int(good)))
    write(OUT/'support.csv',audit)
    pieces=[]
    for mode in ('base','fixed','guard','color','combined'):
        sub=[r for r in seq if r['mode']==mode]
        for src in sorted(sign):
            q=[r for r in sub if r['src']==src]
            pieces.append(dict(mode=mode,src=src,known=len(q),found=sum(bool(r['rank']) for r in q),
                                side_found=sum(bool(r['side_rank']) for r in q)))
    write(OUT/'pieces.csv',pieces)
    write(OUT/'metrics.csv',metrics);write(OUT/'pairs.csv',seq);write(OUT/'controls.csv',controls)
    for k in ('Y_rank','Y_side_rank'):print(k,Counter(r[k] for r in controls if r['mode']=='combined_null'))

if __name__=='__main__':assess()
