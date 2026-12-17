"""Rescore fixed physical seam hypotheses without target pairs or page coordinates."""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d as blur, median_filter
from replay_s09h import lists, images, ranking, write
from signals_s09h import signals
OUT=Path(__file__).parent/'docs/S09i'
MODES=('base','joint','direction','contour','mirrored','wrong_shape','base_no_line','joint_no_line','joint_no_ink')

def profile(im,right):
    b,g,r,m=im.transpose(2,0,1).astype('f')
    # Mask the saturated red scan background while keeping dark strokes.
    paper=(m>0)&((g>=70)|(r<145))
    l=paper.argmax(1);h=96-paper[:,::-1].argmax(1)
    y=np.arange(len(im))
    valid=(h-l>46)&(y>=18)&(y<len(im)-18)
    pos=h if right else l
    clean=median_filter(pos.astype(float),size=3)
    if valid.any():clean=np.interp(y,y[valid],clean[valid])
    sm=[blur(clean,k) for k in (1.6,6.,21.)]
    dark=np.clip((158-r)/113,0,1)*np.clip((152-g)/95,0,1)*paper
    # Probe the same global dy/dx from opposite sides, starting just beyond the cut.
    x=(-1 if right else 1)*np.arange(1,14)
    col=(pos[:,None]+x).clip(0,96)
    rays=[]
    for slope in (-2.,-1.25,-.75,-.375,0.,.375,.75,1.25,2.):
        row=(y[:,None]+np.rint((x+.5*np.sign(x))*slope).astype(int)).clip(0,len(im)-1)
        rays.append(dark[row,col].mean(1))
    rays=blur(np.stack(rays),1.6,axis=1)
    rays-=rays.mean(0)
    feat=np.vstack([valid,np.clip(sm[0]-sm[1],-2,2),np.clip(sm[1]-sm[2],-4,4),rays])*valid
    return np.pad(feat,((0,0),(0,512-len(y)))).astype('f')

def compatibility(a,b,mask):
    # Both terms are measured only on the shared, valid part of the seam.
    def dot(u,v):return np.sum(np.einsum('ijk,ijk->ik',u,v)*mask,axis=1)
    def score(u,v,p):return 2*dot(u,v)/(dot(u,u)+dot(v,v)+p)
    fine=score(a[:,1:2],b[:,1:2],12.)
    wide=score(a[:,2:3],b[:,2:3],32.)
    u,v=a[:,3:],b[:,3:]
    denom=dot(u,u)+dot(v,v)+1.5
    return 2*dot(u,v)/denom,2*dot(u,v[:,::-1])/denom,.65*fine+.35*wide

def additions(imgs,y,valid):
    left,right=[np.stack([profile(im,r) for im in imgs]) for r in (False,True)]
    result=np.zeros((3,*valid.shape),'f')
    ii,jj=np.nonzero(valid)
    for k in range(0,len(ii),256):
        i,j=ii[k:k+256],jj[k:k+256]
        row=np.arange(512)[None,:]-y[i,j,None]
        a=right[i]
        b=left[j[:,None],:,row.clip(0,511)].transpose(0,2,1)
        mask=(row>=0)&(row<512)&(a[:,0]>0)&(b[:,0]>0)
        assert mask.sum(1).min()>=155
        result[:,i,j]=compatibility(a,b,mask)
    return result

def predict(x,y,mode,work):
    rows=lists(x,y)
    write(work/(mode+'.csv'),rows)
    used={}
    for r in rows:
        if r['rank']:
            num=used.setdefault(r['src'],{})
            assert r['rank'] not in num and r['dst'] not in num.values()
            num[r['rank']]=r['dst']
    assert len(used)==189 and all(len(v)==5 for v in used.values())

def run(folder,prev,work):
    imgs=images(folder)
    with np.load(prev/'peaks.npz') as z:y,s,x=z['y'][:,:,0],z['s'][:,:,0],z['x']
    assert len(imgs)==378 and np.isfinite(x).sum()==124608
    assert np.array_equal(ranking(s),x)
    predict(x,y,'base',work)
    assert (work/'base.csv').read_bytes()==(prev/'repeat.csv').read_bytes()
    ink,line,_=signals(imgs,y,s)
    d,mir,c=additions(imgs,y,np.isfinite(x))
    np.savez_compressed(work/'features.npz',direction=d,mirrored=mir,contour=c,ink=ink,line=line)
    joint=s+.30*d+.42*c
    for name,val in zip(MODES[1:],(joint,s+.30*d,s+.42*c,s+.30*mir+.42*c,
                                  s+.30*d-.42*c,s-line,joint-line,joint-ink),strict=True):
        score=ranking(val)
        assert np.array_equal(np.isfinite(score),np.isfinite(x))
        predict(score,y,name,work)
    print('All lists locked for evaluation.')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
