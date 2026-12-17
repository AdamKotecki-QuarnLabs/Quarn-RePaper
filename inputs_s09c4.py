"""Reproduce the native experimental tiles and extract independently the visible PNGs."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys

def native(pdf,dest):
    from trial_s09c3 import pages,maskmap,pieces
    originals=list(pages(pdf));m=maskmap(originals[0].shape)
    crops={k:(x,y,r) for k,x,y,r in pieces(m) if r.sum()>=140}
    active=[]
    for i in range(len(originals)):
        rng=np.random.default_rng(5110+i)
        active.extend((i,k) for k in crops if rng.random()>=.05)
    rng=np.random.default_rng(614)
    rng.shuffle(active)
    dest.mkdir(exist_ok=True,parents=True)
    for j,(i,k) in enumerate(active,1):
        x,y,r=crops[k]
        v=originals[i][y:y+r.shape[0],x:x+r.shape[1]]
        a=np.stack((np.where(r,v,0),r.astype('uint8')*255),axis=-1)
        if rng.integers(2):a=a[::-1,::-1]
        Image.fromarray(a,'LA').save(dest/f'{j:04d}.png',compress_level=1)

def plates(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    i=0
    for p in sorted(src.glob('*.png')):
        im=np.asarray(Image.open(p).convert('RGB')).astype('int16')
        for j in range(140):
            x=j%20*70;y=j//20*302
            tile=im[y+24:y+302,x:x+70]
            alpha=np.clip((39-(tile[:,:,2]-tile[:,:,0]))/39,0,1)
            if alpha.max()<.5:continue
            u,v=np.where(alpha>.04)
            box=np.s_[u.min():u.max()+1,v.min():v.max()+1]
            gray=np.clip((tile[:,:,0]-41*(1-alpha))/np.maximum(.04,alpha),0,255)
            a=np.stack((gray,alpha*255),axis=-1).round().astype('uint8')[box]
            i+=1
            Image.fromarray(a,'LA').save(dest/f'{i:04d}.png',compress_level=1)
    assert i==4312
if __name__=='__main__':globals()[sys.argv[1]](*map(Path,sys.argv[2:]))
