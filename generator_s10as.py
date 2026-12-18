"""Development comparison: projected 2-D stroke/color vs frozen 1-D retrieval.
Only query roots are selected from partial reference; scores see every physical candidate,
both orientations and all permitted vertical lags, not destination labels.
"""
import argparse,csv,hashlib,json,time
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter1d as smooth
from learn_s10ap import load_images
from evaluate_s10al import directions,verify
from paper_s09d import ranking
from search_s10am import physical_order

MODES=('stroke','color','fused','shape')
SETTINGS={'p2':(.5,77,15,9,28.6),'p3':(1.,54,11,6,10.),'p4':(1.,37,7,4,7.)}

def projection(im,right,margin):
    m=im[:,:,3]>=128;h,w=m.shape;ys=np.arange(h);valid=(m.sum(1)>25)&(ys>=margin)&(ys<h-margin)
    edge=w-1-m[:,::-1].argmax(1) if right else m.argmax(1)
    rgb=im[:,:,:3].astype('f');gray=rgb.mean(2)
    # White outside mask; gradients are sampled only well inside the paper.
    g=np.where(m,gray,230).astype('f')
    g=cv2.GaussianBlur(g,(0,0),.9)
    gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    Jxy=cv2.GaussianBlur(gx*gy,(0,0),1.6);Jyy=cv2.GaussianBlur(gy*gy,(0,0),1.6)
    slope=np.clip(-Jxy/(Jyy+60),-1.6,1.6)
    # In-plane tangent estimated from a local 2-D structure tensor.
    # Trace the interior stroke to the physical edge; preserve chromatic channels.
    inward=-1 if right else 1;d=np.arange(2,13);x=(edge[:,None]+inward*d[None,:]).clip(0,w-1);y=ys[:,None]
    ok=m[y,x]&valid[:,None]&(np.abs(x-edge[:,None])==d)
    q=rgb[y,x];dark=np.clip((185-q.mean(2))/140,0,1)
    red=np.clip((q[:,:,0]-np.minimum(q[:,:,1],q[:,:,2]))/95,0,1)*dark
    green=np.clip((q[:,:,1]-np.minimum(q[:,:,0],q[:,:,2]))/95,0,1)*dark
    blue=np.clip((q[:,:,2]-np.minimum(q[:,:,0],q[:,:,1]))/95,0,1)*dark
    sl=slope[y,x];pos=np.clip(sl,0,1)*dark;neg=np.clip(-sl,0,1)*dark
    features=np.stack([dark,pos,neg,red,green,blue],axis=0)
    # Nearer observations dominate; fractional endpoint positions are splatted linearly.
    target=y-inward*d[None,:]*sl;low=np.floor(target).astype(int);frac=target-low;weights=np.exp(-d/6.)[None,:]*ok
    a=np.zeros((6,h),'f');den=np.zeros(h,'f')
    for ix,ww in ((low,1-frac),(low+1,frac)):
        wt=(weights*ww)*((ix>=0)&(ix<h));ii=ix.clip(0,h-1)
        np.add.at(den,ii.ravel(),wt.ravel())
        for c in range(6):np.add.at(a[c],ii.ravel(),(features[c]*wt).ravel())
    a=a/np.maximum(den,0.12)[None,:]
    # Reduce effect of mask discontinuities; retain morphology separately.
    contour=np.interp(ys,ys[valid],edge[valid]) if valid.any() else np.zeros(h)
    contour=smooth(contour,.7)-smooth(contour,6)
    f=np.vstack([smooth(a,.85,axis=1),contour])*valid
    return np.vstack([f,f*f,valid]).astype('f')

def peak(z,lags,sep):
    v=z.copy();scores=[];pos=[];r=np.arange(len(v));g=np.arange(v.shape[1])[None,:]
    for _ in range(3):
        ix=v.argmax(1);scores.append(v[r,ix]);pos.append(lags[ix]);v[np.abs(g-ix[:,None])<=sep]=-np.inf
    return np.stack(scores,1),np.stack(pos,1)

def scores_for(r,l,lags,nfft,min_rows,sep,allowed):
    def conv(a,b):return fft.irfft(a*b.conj(),n=nfft)[:,:,lags]
    xy=conv(r[:7],l[:,:7]);aa=conv(r[7:14],l[:,14:15]);bb=conv(r[14:15],l[:,7:14])
    cnt=np.rint(conv(r[14:15],l[:,14:15])[:,0]);norm=(aa+bb).clip(0)
    # Regularized Dice minus disagreement. No tuning on reference.
    sim=2*xy/(norm+np.array([3.,1.5,1.5,.5,.5,.5,18.])[None,:,None])
    dis=np.maximum(0,norm-2*xy)/(norm+np.array([4.,2.,2.,1.,1.,1.,18.])[None,:,None])
    stroke=sim[:,0]-.27*dis[:,0]+.25*(sim[:,1]+sim[:,2])-.08*(dis[:,1]+dis[:,2])
    color=(sim[:,3:6]-.27*dis[:,3:6]).sum(1)
    shape=sim[:,6]
    fused=stroke+.35*color+.16*shape
    valid=(cnt>=min_rows)&allowed[:,None]
    return {k:peak(np.where(valid,v,-np.inf),lags,sep) for k,v in zip(MODES,(stroke,stroke+.65*color,fused,shape))}

def generate(folder,keydir,mat,out,ds):
    start=time.monotonic();cv2.setNumThreads(1);scale,min_rows,sep,margin,tol=SETTINGS[ds]
    verify(keydir,'key.sha256');verify(mat,'matrix.sha256')
    rows=list(csv.DictReader((folder/'pieces.csv').open()));heights={r['id']:int(r['rect_h']) for r in rows}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    with np.load(mat/'matrix.npz') as z:ids=list(map(str,z['ids']));S=z['S'];D=z['D']
    assert ids==[r['id'] for r in rows if not int(r['review'])]
    ix={v:i for i,v in enumerate(ids)}
    roots=sorted({ix[x.split(':')[0]]*2+int(x.split(':')[1]) for x,_,_,_ in dirs})
    # Explicitly restrict the expensive new scorer to query roots, not target labels.
    del dirs
    imgs=[]
    for _,a in load_images(folder,scale):imgs.extend((a,a[::-1,::-1].copy()))
    lens=np.array([len(a) for a in imgs]);L=[projection(a,False,margin) for a in imgs];R={i:projection(imgs[i],True,margin) for i in roots}
    groups=[q for q in (np.where(lens<=256)[0],np.where(lens>256)[0]) if len(q)]
    spectra={};n=len(lens);N=len(roots)
    V=np.full((len(MODES),N,n,3),-np.inf,'f');G=np.zeros_like(V,dtype='i2')
    for ri,i in enumerate(roots):
        for gi,inds in enumerate(groups):
            h=int(lens[i]);w=int(lens[inds].max());nfft=fft.next_fast_len(h+w-1);lags=np.arange(-w+min_rows,h-min_rows+1)
            if not len(lags):continue
            k=gi,nfft
            # Cache by FFT length but bound memory; group roots by length would be faster.
            if k not in spectra:
                if len(spectra)>=4:spectra.clear()
                a=np.zeros((len(inds),15,nfft),'f')
                for t,j in enumerate(inds):a[t,:,:lens[j]]=L[j]
                spectra[k]=fft.rfft(a,axis=-1)
            r=fft.rfft(R[i],n=nfft)
            # Bound peak allocations: process chunks of 256 oriented targets.
            for lo in range(0,len(inds),256):
                j=inds[lo:lo+256];v=scores_for(r,spectra[k][lo:lo+256],lags,nfft,min_rows,sep,j//2!=i//2)
                for c,k2 in enumerate(MODES):V[c,ri,j],G[c,ri,j]=v[k2]
        if ri%5==0:print(ds,ri,N,round(time.monotonic()-start,1),flush=True)
    # Baseline uses its original full reciprocal normalization; new score is root-local.
    B=ranking(S[:,:,0])[roots]
    # Baseline lag stored in original pixels (P2), full scale for P3/P4.
    out.mkdir(exist_ok=True,parents=True);p=out/'retrieval.npz'
    np.savez_compressed(p,ids=np.array(ids),roots=roots,modes=MODES,V=V,G=G,B=B,baseS=S[roots],baseD=D[roots],scale=scale,tol=tol)
    (out/'retrieval.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  retrieval.npz\n')
    print(ds,'done',N,time.monotonic()-start,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ds',choices=SETTINGS)
    for k in ('folder','keydir','mat','out'):p.add_argument(k,type=Path)
    a=p.parse_args();generate(a.folder,a.keydir,a.mat,a.out,a.ds)
