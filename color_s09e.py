"""Exploratory colour-aware terminal profiles from physical paper."""
import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d as smooth,median_filter
from context_s09e import images,rows,OUT,apply,write,ranking
from guard_s09e import guard
import sys

def profile(img,pitch=123.):
    b,g,r,m=img.astype('f').transpose(2,0,1)
    sheet=(m>0)&((g>=85)|(r<135))
    x=np.arange(18,79)
    edge=len(img)-1-sheet[::-1,x].argmax(0)
    edge=median_filter(edge,size=3,mode='nearest')
    idx=(edge[None,:]-np.arange(1,8)[:,None]).clip(0,len(img)-1)
    ink=np.clip((158-r[idx,x])/125.,0,1)*sheet[idx,x]
    paper=np.clip((216-r)/100,0,1)*(g>118)*(m>0)
    v=paper[:,20:77].mean(1)
    v[:35]=0;v[-35:]=0
    z=np.exp(2j*np.pi*np.arange(len(v))/pitch)@v
    return smooth(edge.astype('f'),1.3),np.angle(z)*pitch/(2*np.pi),abs(z)/max(v.sum(),1),smooth(ink.mean(0),2.)

def match(imgs,pitch=123.):
    p,phase,q,ink=map(np.stack,zip(*(profile(im,pitch) for im in imgs)))
    out=np.full((len(imgs),len(imgs)),-np.inf,'f')
    strong=np.minimum(q[:,None],q[None,:])
    for k in range(-6,7):
        a,b=slice(6,55),slice(6+k,55+k)
        u=p[:,None,a]+p[None,:,::-1][:,:,b]+1
        mid=u.mean(-1)
        loss=np.minimum(np.abs(u-mid[:,:,None]),12.).mean(-1)
        delta=np.abs((mid-phase[:,None]-phase[None,:]+pitch/2)%pitch-pitch/2)
        rule=np.minimum(1,strong/.45)*np.exp(-.5*(delta/8)**2)
        x,y=ink[:,None,a],ink[None,:,::-1][:,:,b]
        gap=((x-y)**2).sum(-1)
        mass=(x*x+y*y).sum(-1)
        ink_score=(mass-1.6*gap)/(mass+3)
        score=-loss/4.-.045*abs(k)+1.2*rule+1.15*ink_score
        np.maximum(out,score,out=out)
    return ranking((out+out.T)/2)

def run(folder,work):
    with np.load(work/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    old=rows(x,t,y)
    fresh=match(images(folder))
    ctx,_=apply(x,t,fresh,d,h)
    for name,value in [('color',fresh),('combined',ctx)]:
        write(OUT/(name+'.csv'),guard(old,rows(x,t,value)))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
