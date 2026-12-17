"""Reproduce long edge scores before reading any locations. Retain separated peaks."""
import numpy as np
from pathlib import Path
import sys
from scipy import fft
from context_s09e import images,rows,write
from darpa_s09g import reserve
from paper_s09d import long_edge,ranking
from edges_s09a import read
OUT=Path(__file__).parent/'docs/S09h'
LAG=np.arange(-340,341)
def curve(r,l):
    def conv(a,b):return fft.irfft(a*b.conj(),n=1024)[:,:,LAG]
    xy=conv(r[:4],l[:,:4])
    v=conv(r[4:8],l[:,8:9])+conv(r[8:9],l[:,4:8])
    count=conv(r[8:9],l[:,8:9])[:,0]
    v=v.clip(0)
    sim=2*xy/(v+np.array([3.,3.,1.,18.])[None,:,None])
    ink=sim[:,:2]-.27*((v[:,:2]-2*xy[:,:2])/(v[:,:2]+4))
    total=ink[:,0]+.28*ink[:,1]+.34*sim[:,2]+.16*sim[:,3]
    return total,count

def peaks(scores,k=3,gap=45):
    v=scores.copy()
    yy=np.arange(len(v))
    positions=[];values=[]
    for _ in range(k):
        j=v.argmax(1);m=v[yy,j]
        y=LAG[j];positions.append(np.where(np.isfinite(m),y,999))
        values.append(m)
        v[np.abs(LAG[None,:]-y[:,None])<gap]=-np.inf
    return np.stack(positions,1).astype('i2'),np.stack(values,1).astype('f')

def profiles(imgs):
    return [fft.rfft(np.stack([long_edge(im,right) for im in imgs]),n=1024) for right in [False,True]]
def short_slots():
    return [{k:int(v) if k in ('src','dst','turn','rank','side_rank') else v for k,v in r.items()}
            for r in read(OUT.parent/'S09e/auto.csv') if r['side'] in 'BT']
def lists(x,t):
    return reserve(short_slots(),rows(x,t,np.full_like(x,-np.inf)))

def run(folder,matrix,work):
    imgs=images(folder)
    left,right=profiles(imgs)
    n=len(imgs)
    assert n==378
    y=np.zeros((n,n,3),'i2');s=np.zeros((n,n,3),'f')
    for i in range(n):
        score,count=curve(right[i],left)
        ok=(count>=154.5)&(np.arange(n)[:,None]//2!=i//2)
        y[i],s[i]=peaks(np.where(ok,score,-np.inf))
    x=ranking(s[:,:,0])
    with np.load(matrix) as z:
        valid=np.isfinite(x)
        assert np.array_equal(valid,np.isfinite(z['x']))
        assert np.array_equal(z['h'],[len(im) for im in imgs])
        assert np.array_equal(z['lag'][valid],y[:,:,0][valid])
        assert np.array_equal(z['x'],x)
    write(work/'repeat.csv',lists(x,y[:,:,0]))
    assert (work/'repeat.csv').read_bytes()==(OUT.parent/'S09e/auto.csv').read_bytes()
    np.savez_compressed(work/'peaks.npz',y=y,s=s,x=x)
    print('assignments, orientations and scores agree',valid.sum())
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
