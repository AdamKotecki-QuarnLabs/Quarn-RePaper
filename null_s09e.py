"""Permute the lateral evidence while keeping short-end measurements and true list budgets."""
import numpy as np
from pathlib import Path
import sys
from context_s09e import apply,permute,rows,OUT
def pack(opts,n):
    arr=np.zeros((n,4,5,3),np.uint8)
    for r in opts:
        arr[r['src']-1,'RLBT'.index(r['side']),r['side_rank']-1]=r['dst'],r['turn'],r['rank']
    return arr

def main(folder):
    with np.load(folder/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    rng=np.random.default_rng(20261217)
    seq=[]
    for _ in range(100):
        p=permute(h,rng);ix=np.ix_(p,p)
        m,_=apply(x[ix],t[ix],y,d,h)
        seq.append(pack(rows(x,t,m),len(x)//2))
    np.savez_compressed(OUT/'null.npz',lists=np.stack(seq))
if __name__=='__main__':main(Path(sys.argv[1]))
