"""Evaluate saved predictions. Changing any frozen file invalidates the run."""
from smooth_s09f import OUT,write
from eval_s09e import read,unpack,ranks,physical
import hashlib
import numpy as np
from collections import Counter

def verify():
    for name in ['pre','lists','control_pre','control','local_pre','local_lists']:
        for line in (OUT/(name+'.sha256')).read_text().splitlines():
            h,f=line.split()
            assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h

def proposals(arr):
    return {(i+1,int(dst),side,int(turn)) for i,block in enumerate(arr)
            for side,items in zip('BT',block[2:]) for dst,turn,rank in items if rank}

def evaluate(arr,questions):
    seq=[]
    for axis,i,j,side,turn in questions:
        rank,side_rank=ranks(arr,i,j,side,turn)
        seq.append(dict(axis=axis,src=i,dst=j,side=side,turn=turn,rank=rank,side_rank=side_rank))
    return seq

def stats(q):
    y=[r for r in q if r['axis']=='Y']
    hit=[r for r in q if r['rank']]
    return dict(short=sum(bool(r['rank']) for r in y),long=sum(r['axis']=='X' for r in hit),
                side_short=sum(bool(r['side_rank']) for r in y),
                side_long=sum(bool(r['side_rank']) and r['axis']=='X' for r in q),
                first=sum(r['rank']==1 for r in hit),directions=len(hit),
                pairs=len({frozenset((r['src'],r['dst'])) for r in hit}),
                sources=len({r['src'] for r in hit}))

def assess():
    verify()
    signs,targets,_=physical(read(OUT.parent/'S09c2/a_key.csv'))
    questions=[(axis,i,j,('RL' if axis=='X' else 'BT')[signs[i]^back],signs[i]^signs[j]) for axis,a,b in sorted(targets) for i,j,back in ((a,b,0),(b,a,1))]
    known={(i,j,s,t) for axis,i,j,s,t in questions if axis=='Y'}
    metrics=[];trace=[];dist=[];summary=[]
    for mode in ('single','average','local','local_average','short_off','reserve_off','both_off'):
        arr=unpack(OUT/(mode+'.csv'))
        q=evaluate(arr,questions)
        trace.extend(dict(mode=mode,**r) for r in q)
        metrics.append(dict(mode=mode,**stats(q)))
        if mode not in ('single','average','local','local_average'):continue
        ref=proposals(arr)
        weights=[];values=[]
        with np.load(OUT/(mode+'.npz')) as z:
            p0=z['samples'][0];counts=Counter(z['samples'][1:])
            for p,m in zip(z['pitches'],z['lists']):
                if p==p0:assert np.array_equal(arr,m)
                other=proposals(m)
                same=ref & other
                d=dict(mode=mode,pitch=p,n=counts[p],**stats(evaluate(m,questions)),
                       slots=len(ref),kept=len(same),full_hits=len(ref & known),same_hits=len(same & known))
                assert len(ref)==len(other)
                dist.append(d);weights.append(counts[p]);values.append(d)
        avg=lambda k:float(np.average([r[k] for r in values],weights=weights))
        summary.append(dict(mode=mode,retention_pct=round(100*avg('kept')/len(ref),3),
                        correct_retention_pct=round(100*avg('same_hits')/len(ref & known),3),
                        short_min=min(r['short'] for r in values),short_mean=round(avg('short'),3),
                        short_max=max(r['short'] for r in values),side_mean=round(avg('side_short'),3)))
    for name,data in [('full',metrics),('pairs',trace),('subsets',dist),('summary',summary)]:
        write(OUT/(name+'.csv'),data)
if __name__=='__main__':assess()
