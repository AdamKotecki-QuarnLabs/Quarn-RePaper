"""Sparse crossing-event retrieval with displacement voting.
Development query roots only; every physical ID and both orientations remain candidates.
No target labels used to calculate scores.
"""
import argparse,csv,hashlib,time
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from scipy.signal import find_peaks,peak_widths
from scipy.ndimage import gaussian_filter1d
from generator_s10as import projection,SETTINGS,peak
from learn_s10ap import load_images
from evaluate_s10al import verify

MODES=('vote','normalized','distinct')
MAX_EVENTS=64

def events(profile):
    """Return locations, descriptors, and weights of projected local crossing strokes."""
    ink=profile[0];mask=profile[14]>0
    signal=np.maximum(ink,.7*profile[3:6].max(0))*mask
    pos,props=find_peaks(np.pad(signal,1),height=.075,prominence=.035,distance=3)
    pos=pos-1
    if not len(pos):return np.empty(0,'i2'),np.empty((0,11),'f'),np.empty(0,'f')
    prom=props['prominences'];width=peak_widths(np.pad(signal,1),pos+1,rel_height=.5)[0]
    if len(pos)>MAX_EVENTS:
        ix=np.sort(np.argsort(-prom,kind='stable')[:MAX_EVENTS]);pos, width,prom=pos[ix],width[ix],prom[ix]
    y=np.arange(-4,5)[None,:]+pos[:,None];y=y.clip(0,len(ink)-1)
    # Weighted normalized directions and colors describe local projected 2D stroke.
    mass=np.maximum(.02,ink[y].sum(1));rat=profile[1:6,y].sum(2).T/mass[:,None]
    window=ink[y];sh=window[:,[0,2,6,8]]/np.maximum(.05,window.max(1))[:,None]
    desc=np.column_stack([np.clip(rat,0,1.5),np.log1p(width)/3,signal[pos],sh]).astype('f')
    weight=np.sqrt(np.clip(prom,.035,1.)*np.clip(signal[pos],.075,1.)).astype('f')
    return pos.astype('i2'),desc,weight

def packed(items):
    n=len(items);m=max(1,max(len(e[0]) for e in items));p=np.zeros((n,m),'i2');d=np.zeros((n,m,11),'f');w=np.zeros((n,m),'f')
    for i,(a,b,c) in enumerate(items):p[i,:len(a)]=a;d[i,:len(a)]=b;w[i,:len(a)]=c
    return p,d,w

def vote_chunk(root,target,rv,lv,min_rows,sep,allowed):
    rp,rd,rw=root;tp,td,tw=target
    n,m=tp.shape;h=len(rv);l=lv.shape[1];lo=-l+min_rows;hi=h-min_rows
    lags=np.arange(lo,hi+1);W=len(lags)
    if W<=0 or not len(rp):return {k:(np.full((n,3),-np.inf,'f'),np.zeros((n,3),'i2')) for k in MODES}
    accum=np.zeros((n,W),'f');strong=np.zeros_like(accum)
    # Gaussian descriptor affinity across slope, color, width, intensity and shape.
    scales=np.array([.40,.40,.30,.30,.30,.25,.35,.55,.55,.55,.55],'f')
    ii=np.arange(n)[:,None]
    for i in range(len(rp)):
        dist=((td-rd[i])/scales)**2;sim=np.exp(-.5*dist.sum(2))
        wt=sim*np.sqrt(rw[i]*tw);wt=np.where((tw>0)&(sim>=.08),wt,0)
        lag=rp[i].astype(int)-tp.astype(int)-lo
        for off,g in ((-2,.35),(-1,.75),(0,1.),(1,.75),(2,.35)):
            k=lag+off;valid=(k>=0)&(k<W);kk=k.clip(0,W-1);v=wt*g*valid
            np.add.at(accum,(ii,kk),v)
            # Strongly distinctive descriptors contribute disproportionately; no hard matching to labels.
            np.add.at(strong,(ii,kk),v*sim)
    nfft=fft.next_fast_len(h+l-1);R=fft.rfft(rv.astype('f'),n=nfft);L=fft.rfft(lv.astype('f'),n=nfft,axis=1)
    overlap=np.rint(fft.irfft(R[None,:]*L.conj(),n=nfft,axis=1)[:,lags])
    valid=(overlap>=min_rows)&allowed[:,None]&(accum>1e-5)
    # Sum of votes favours multiple compatible crossings, normalization controls density bias.
    den=np.sqrt((.5+rw.sum())*(.5+tw.sum(1)))[:,None]
    modes=(accum,accum/den,strong/np.sqrt(den))
    return {k:peak(np.where(valid,v,-np.inf),lags,sep) for k,v in zip(MODES,modes)}

def generate(folder,prior,out,ds):
    start=time.monotonic();cv2.setNumThreads(1);scale,min_rows,sep,margin,tol=SETTINGS[ds]
    verify(prior,'retrieval.sha256')
    with np.load(prior/'retrieval.npz') as z:ids=list(map(str,z['ids']));roots=z['roots'];assert float(z['scale'])==scale
    imgs=[];check=[]
    for id,a in load_images(folder,scale):check.append(id);imgs.extend((a,a[::-1,::-1].copy()))
    assert ids==check
    left=[projection(a,False,margin) for a in imgs];right={int(i):projection(imgs[i],True,margin) for i in roots}
    ev=[events(p) for p in left];re={i:events(p) for i,p in right.items()};P,D,W=packed(ev)
    lens=np.array([p.shape[1] for p in left]);groups=[q for q in (np.where(lens<=256)[0],np.where(lens>256)[0]) if len(q)]
    masks=[]
    for inds in groups:
        l=int(lens[inds].max());buf=np.zeros((len(inds),l),'f')
        for k,j in enumerate(inds):buf[k,:lens[j]]=left[j][14]
        masks.append(buf)
    N=len(roots);n=len(imgs);S=np.full((3,N,n,3),-np.inf,'f');G=np.zeros_like(S,dtype='i2')
    for ri,i in enumerate(roots):
        for inds,m in zip(groups,masks):
            for lo in range(0,len(inds),256):
                j=inds[lo:lo+256];v=vote_chunk(re[int(i)],(P[j],D[j],W[j]),right[int(i)][14],m[lo:lo+256],min_rows,sep,j//2!=i//2)
                for k,mode in enumerate(MODES):S[k,ri,j],G[k,ri,j]=v[mode]
        if ri%5==0:print(ds,ri,N,round(time.monotonic()-start,1),flush=True)
    out.mkdir(exist_ok=True,parents=True);p=out/'votes.npz'
    np.savez_compressed(p,ids=np.array(ids),roots=roots,modes=MODES,V=S,G=G,scale=scale,tol=tol,left_counts=np.array([len(e[0]) for e in ev]),root_counts=np.array([len(re[int(i)][0]) for i in roots]))
    (out/'votes.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  votes.npz\n')
    print(ds,'done',N,time.monotonic()-start,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ds',choices=SETTINGS)
    for k in ('folder','prior','out'):p.add_argument(k,type=Path)
    a=p.parse_args();generate(a.folder,a.prior,a.out,a.ds)
