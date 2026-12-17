"""Exploratory terminal-weighted phase. Other geometry and scoring are frozen."""
from smooth_s09f import OUT,generate,average,images,measure,pack,write
from pathlib import Path
from unittest.mock import patch
import color_s09e
import numpy as np
import sys
from color_s09e import profile as original

def local_profile(img,pitch):
    edge,_,_,ink=original(img,pitch)
    b,g,r,m=img[:,20:77].astype('f').transpose(2,0,1)
    v=(np.clip((216-r)/100,0,1)*(g>118)*(m>0)).mean(1)
    v[:35]=0;v[-35:]=0
    pos=np.arange(len(v))
    weight=np.exp((pos-(len(v)-1))/pitch)
    v=v*weight/weight.mean()
    z=np.exp(2j*np.pi*pos/pitch)@v
    return edge,np.angle(z)*pitch/(2*np.pi),abs(z)/max(v.sum(),1),ink

def run(folder,work):
    imgs=images(folder)
    with np.load(work/'s09e/matrix.npz') as data:
        args=[data[k] for k in ('x','lag','y','d','h')]
    samples=measure(imgs)
    with patch.object(color_s09e,'profile',local_profile):
        cache={p:color_s09e.match(imgs,p) for p in sorted({p+i/4 for p in samples for i in range(-3,4)})}
    pitches=np.unique(samples)
    for mode in ('local','local_average'):
        lists=[]
        for p in pitches:
            mat=cache[p] if mode=='local' else average(cache,p)
            pred=generate(*args,mat)
            if p==samples[0]:write(OUT/(mode+'.csv'),pred)
            lists.append(pack(pred,189))
        np.savez_compressed(OUT/(mode+'.npz'),samples=samples,pitches=pitches,lists=lists)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
