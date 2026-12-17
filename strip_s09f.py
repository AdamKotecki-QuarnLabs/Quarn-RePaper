"""Blind printed-strip diagnostic. Input is a segmented scan, never the source page."""
from pathlib import Path
import cv2 as cv
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth,median_filter
from scipy import fft
from paper_s09d import ranking
from context_s09e import rows,write
OUT=Path(__file__).parent/'docs/S09f'

def strips(path):
    img=cv.imread(str(path),-1)
    n,label,boxes,_=cv.connectedComponentsWithStats((img[:,:,3]>128).astype('uint8'))
    pieces=[]
    for i,(x,y,w,h,area) in enumerate(boxes):
        if not i or h<1500 or area<12000:continue
        m=label[y:y+h,x:x+w]==i
        yy=np.arange(h)
        center=(m.argmax(1)+w-1-m[:,::-1].argmax(1))/2
        center=smooth(median_filter(center,15),5)
        ix=(np.rint(center[:,None]+np.arange(-20,21)).astype(int)).clip(0,w-1)
        z=img[y:y+h,x:x+w,1][yy[:,None],ix]
        a=np.where(m[yy[:,None],ix],np.clip((185.-z)/150,0,1),0)
        pieces.append(a.astype('f'))
    rng=np.random.default_rng(692216)
    return [pieces[k][::-1,::-1] if rng.integers(2) else pieces[k] for k in rng.permutation(len(pieces))]

def desc(v):
    edge=smooth(v[:,3:6].mean(1),1.25)
    inside=smooth(v[:,6:9].mean(1),1.8)
    f=np.stack([edge,inside])
    f[:,:50]=0;f[:,-50:]=0
    return np.pad(f,((0,0),(0,1800-len(v))))

def infer(pieces):
    imgs=[a for im in pieces for a in (im,im[::-1,::-1])]
    n=len(imgs)
    left,right=[np.stack([desc(v[:,::step]) for v in imgs]) for step in (1,-1)]
    a,b=[fft.rfft(v,n=3600) for v in (left,right)]
    shifts=np.arange(-180,181)
    s=np.empty((n,n));lag=np.empty((n,n),int)
    for i in range(n):
        xy=fft.irfft(b[i]*a.conj(),n=3600)[:,:,shifts]
        val=2*xy/(8+((right[i]**2).sum(1)+(left**2).sum(2))[:,:,None])
        v=val[:,0]+.22*val[:,1]
        s[i]=v.max(1);lag[i]=shifts[v.argmax(1)]
    return rows(ranking(s),lag,np.full_like(s,-np.inf))
if __name__=='__main__':
    data=strips(Path(sys.argv[1]))
    assert len(data)==30
    write(OUT/'strips.csv',infer(data))
