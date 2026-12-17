"""Remove explicit rule components. The physical ink is still present on paper."""
from pathlib import Path
import numpy as np
from unittest.mock import patch
import sys
import paper_s09d as paper
from color_s09e import profile
from smooth_s09f import generate,OUT,images,write

def no_period(imgs):
    p,_,_,ink=map(np.stack,zip(*(profile(im) for im in imgs)))
    out=np.full((len(imgs),len(imgs)),-np.inf,'f')
    for k in range(-6,7):
        a,b=slice(6,55),slice(6+k,55+k)
        u=p[:,None,a]+p[None,:,::-1][:,:,b]+1
        mid=u.mean(-1)
        loss=np.minimum(np.abs(u-mid[:,:,None]),12.).mean(-1)
        x,y=ink[:,None,a],ink[None,:,::-1][:,:,b]
        gap=((x-y)**2).sum(-1)
        mass=(x*x+y*y).sum(-1)
        ink_score=(mass-1.6*gap)/(mass+3)
        score=-loss/4.-.045*abs(k)+1.15*ink_score
        np.maximum(out,score,out=out)
    return paper.ranking((out+out.T)/2)

def run(folder,work):
    imgs=images(folder)
    with np.load(work/'s09e/matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    fresh=no_period(imgs)
    write(OUT/'short_off.csv',generate(x,t,y,d,h,fresh))
    save=paper.long_edge
    def no_lines(im,right):
        signals=save(im,right)
        signals[[2,6]]=0
        return signals
    with patch.object(paper,'long_edge',no_lines):
        scores,lags=paper.lateral(imgs)
    xx=paper.ranking(scores[0]);tt=lags[0].astype(float)
    # Rebuild reservations without either explicit line term.
    write(OUT/'both_off.csv',generate(xx,tt,fresh,d,h,fresh))
    write(OUT/'reserve_off.csv',generate(x,t,fresh,d,h,fresh))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
