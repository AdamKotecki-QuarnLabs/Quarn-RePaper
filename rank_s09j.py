"""Re-estimate all vertical shifts; no reference positions loaded."""
from pathlib import Path
import sys
import numpy as np
from scipy import fft
from replay_s09h import LAG, images, ranking, long_edge
from rank_s09i import profile, predict

MODES=('joint_no_line','contour_only','joint_with_line')
def bank(imgs,right):
    old=np.stack([long_edge(im,right) for im in imgs])
    new=np.stack([profile(im,right) for im in imgs])
    assert np.array_equal(old[:,8],new[:,0])
    sig=np.concatenate((old[:,:4],new[:,1:]),axis=1)
    mask=old[:,8:9]
    return fft.rfft(sig,n=1024),fft.rfft(sig**2,n=1024),fft.rfft(mask,n=1024)

def curves(r,l,i):
    a,e,m=r; b,f,n=l
    def conv(v):return fft.irfft(v,n=1024)[...,LAG]
    product=a[i]*b.conj()
    energy=e[i]*n.conj()+m[i]*f.conj()
    dot=conv(product[:,:6])*2
    en=conv(energy[:,:6]).clip(0)
    sim=dot/(en+np.array([3,3,1,18,12,32])[None,:,None])
    ink=sim[:,0]-.27*(en[:,0]-dot[:,0])/(en[:,0]+4)+.28*(sim[:,1]-.27*(en[:,1]-dot[:,1])/(en[:,1]+4))
    contour=.16*sim[:,3]+.42*(.65*sim[:,4]+.35*sim[:,5])
    direction=2*conv(product[:,6:].sum(1))/(conv(energy[:,6:].sum(1)).clip(0)+1.5)
    line=.34*sim[:,2]
    count=conv(m[i]*n.conj())[:,0]
    valid=(count>=154.5)&(np.arange(len(b))[:,None]//2!=i//2)
    joint=ink+contour+.30*direction
    return np.stack((joint,contour,joint+line)),valid

def run(folder,prev,work):
    imgs=images(folder); n=len(imgs)
    assert n==378
    left,right=bank(imgs,False),bank(imgs,True)
    with np.load(prev/'peaks.npz') as z: old=z['y'][:,:,0]; prior=z['s'][:,:,0]
    values=np.full((3,n,n),-np.inf,'f'); shifts=np.full((3,n,n),999,'i2')
    fixed=np.full((3,n,n),-np.inf,'f')
    for i in range(n):
        score,ok=curves(right,left,i)
        assert np.array_equal(ok.any(1),np.isfinite(prior[i]))
        score=np.where(ok[None],score,-np.inf)
        best=score.argmax(2)
        values[:,i]=score.max(2)
        shifts[:,i]=np.where(np.isfinite(values[:,i]),LAG[best],999)
        fixed[:,i]=score[:,np.arange(n),(old[i]-LAG[0]).clip(0,len(LAG)-1)]
        if i%50==0:print(i,flush=True)
    for k,mode in enumerate(MODES):predict(ranking(values[k]),shifts[k],mode,work)
    predict(ranking(fixed[0]),old,'fixed_no_line',work)
    np.savez_compressed(work/'matrices.npz',values=values,shifts=shifts,fixed=fixed,old=old)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
