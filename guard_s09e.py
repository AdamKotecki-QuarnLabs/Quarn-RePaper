"""Preserve original slots of long edges. Rerank only candidates for short edges."""
import numpy as np
from context_s09e import OUT,rows,apply,write,permute
from null_s09e import pack
from pathlib import Path
import sys

def guard(old,new):
    by={};lookup={}
    for r in old:
        if r['side'] in 'RL' and r['rank']:
            lookup[r['src'],r['side'],r['turn'],r['dst']]=r['rank']
            by.setdefault(r['src'],{})[r['rank']]=r['dst']
    for r in new:
        if r['side'] not in 'RL':r['rank']=0;continue
        r['rank']=lookup.get((r['src'],r['side'],r['turn'],r['dst']),0)
    for r in sorted(new,key=lambda r:(r['side_rank'],-r['score'])):
        if r['side'] in 'RL':continue
        slots=by.setdefault(r['src'],{})
        if len(slots)<5 and r['dst'] not in slots.values():
            rank=next(i for i in range(1,6) if i not in slots)
            slots[rank]=r['dst'];r['rank']=rank
    return new

def run(folder):
    with np.load(folder/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    old=rows(x,t,y)
    rng=np.random.default_rng(20261217)
    seq=[]
    for i in range(101):
        p=permute(h,rng) if i else np.arange(len(h));ix=np.ix_(p,p)
        m,_=apply(x[ix],t[ix],y,d,h)
        out=guard(old,rows(x,t,m))
        if not i:write(OUT/'guard.csv',out)
        else:seq.append(pack(out,len(x)//2))
    np.savez_compressed(OUT/'guard_null.npz',lists=np.stack(seq))

if __name__=='__main__':run(Path(sys.argv[1]))
