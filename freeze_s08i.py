"""Reproduce S02 without reference images and commit page mosaics to a manifest."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys, io, json, zipfile
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d
from run_s02 import profiles, scores, chain, digest

ROOT=Path(__file__).parent/'docs'
SEED=20261216
cv2.setNumThreads(1)


def verify(path):
    if digest(path)!=json.loads((ROOT/'S01c/results.json').read_text())['sha256']:
        raise ValueError('Wrong archive')


def index(z,g):
    names=set(z.namelist())
    lookup=json.loads(z.read('datasets/D3/mechanical/doc2image.json')) if g=='D3' else {}
    pages={}
    for name in sorted(names):
        if name.startswith(f'datasets/{g}/mechanical/') and '/strips/' in name and name.endswith(('.jpeg','.jpg')):
            pages.setdefault(name.split('/')[3],[]).append(name)
    if len(pages)!={'D2':20,'D3':100}[g] or sum(map(len,pages.values()))!={'D2':507,'D3':2292}[g]:
        raise ValueError('Missing strips')
    for doc,keys in pages.items():
        ref='datasets/'+lookup[doc] if g=='D3' else f'datasets/D2/integral/{doc}.TIF'
        if ref not in names or any(maskfile(k) not in names for k in keys):
            raise ValueError('Incomplete data')
        yield doc,keys,ref


def maskfile(k):
    return str(Path(k).parent.parent/'masks'/(Path(k).stem+'.npy'))


def readstrip(z,k):
    with Image.open(io.BytesIO(z.read(k))) as im:
        gray=np.array(im.convert('L'))
    mask=np.load(io.BytesIO(z.read(maskfile(k))),allow_pickle=False)>0
    if mask.shape!=gray.shape:
        raise ValueError('Bad geometry')
    return mask,gray


def vertical(a,b):
    # y on left strip corresponds to y-shift on right. Correlate high-pass silhouettes.
    left=a.shape[1]-1-a[:,::-1].argmax(1).astype(float)
    right=b.argmax(1).astype(float)
    left-=uniform_filter1d(left,133)
    right-=uniform_filter1d(right,133)
    common=min(len(left),len(right))
    l=left[210:common-210]
    r=right[110:common-110]
    cc=cv2.matchTemplate(r.astype('f')[:,None],l.astype('f')[:,None],cv2.TM_CCORR_NORMED).ravel()
    best=int(cc.argmax())
    return (100-best,float(cc[best]))


def mosaic(data):
    n=len(data)
    mat=[]; target=[]
    for i,((a,_),(b,_)) in enumerate(zip(data,data[1:])):
        dy,score=vertical(a,b)
        w=1. if score>=.43 else 0.
        row=np.zeros(n); row[i:i+2]=[-w,w]
        mat.append(row); target.append(w*dy)
    heights=np.array([len(m) for m,_ in data])
    offsets=np.linalg.lstsq(np.vstack((mat,.055*np.eye(n))),
                          np.r_[target,-.055*heights/2],rcond=None)[0]
    offsets=np.rint(offsets-offsets.min()).astype(int)+12
    h=int(max(offsets+heights))+12
    layers=[]; x=150.
    for (m,im),y0 in zip(data,offsets):
        left=m.argmax(1); right=m.shape[1]-1-m[:,::-1].argmax(1)
        good=np.flatnonzero(m.any(1)&(right-left>=24))[100:-100]
        slope,intercept=np.polyfit(good,(left[good]+right[good])/2,1)
        width=float(np.median(right[good]-left[good]+1))
        cx=intercept+slope*len(m)/2
        tr=cv2.getRotationMatrix2D((cx,len(m)/2),-float(np.degrees(np.arctan(slope))),1.)
        tr[:,2]+=[x+width/2-cx,int(y0)]
        layers.append((tr,x,width))
        x+=width
    out=np.full((h,int(x+150)),226,np.uint8)
    hits=np.zeros_like(out)
    for (m,im),(tr,x0,width) in zip(data,layers):
        lo=max(0,int(x0)-150); hi=min(out.shape[1],int(x0+width)+150)
        local=tr.copy(); local[0,2]-=lo
        def rot(a):
            return cv2.warpAffine(a,local,(hi-lo,h),flags=cv2.INTER_NEAREST)
        ok=rot(m.astype('uint8')).astype(bool)
        # Standard painter order. Track every overlap, including covered pixels.
        out[:,lo:hi][ok]=rot(im)[ok]
        hits[:,lo:hi]+=ok
    ys,xs=np.where(hits.any(1))[0],np.where(hits.any(0))[0]
    top,l=int(ys[0]),int(xs[0])
    geom=[dict(start=round(x-l,2),width=w,affine=(tr-[[0,0,l],[0,0,top]]).round(9).tolist())
          for tr,x,w in layers]
    return out[top:ys[-1]+1,l:xs[-1]+1],geom,int((hits>1).sum()),int((hits>0).sum())


def blind(samples):
    order=chain(scores([profiles(m,im) for m,im in samples])['combined'])
    return order,mosaic([samples[i] for i in order])


def make(job):
    archive,out,g,doc,keys,perm=job
    with zipfile.ZipFile(archive) as z:
        anon=[readstrip(z,keys[i]) for i in perm]
    order,(image,geom,overlap,area)=blind(anon)
    ids=[int(perm[i])+1 for i in order]
    name=f'{g}_{doc}.png'
    if not cv2.imwrite(str(out/name),image,[cv2.IMWRITE_PNG_COMPRESSION,2]):
        raise IOError(name)
    return dict(group=g,doc=doc,order=ids,image=name,sha256=digest(out/name),
                geometry=geom,overlap=overlap,area=area)


def run(archive,out,workers=4):
    verify(archive)
    out=Path(out); out.mkdir(exist_ok=False,parents=True)
    jobs=[]
    with zipfile.ZipFile(archive) as z:
        for g in ('D2','D3'):
            rng=np.random.default_rng(SEED)
            for doc,keys,_ in index(z,g):
                jobs.append((archive,out,g,doc,keys,rng.permutation(len(keys))))
    with ProcessPoolExecutor(int(workers)) as pool:
        rows=list(pool.map(make,jobs))
    path=out/'frozen.json'
    path.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
    print(digest(path),flush=True)
    for g in ('D2','D3'):
        old=json.loads((ROOT/'S02'/f'{g}.json').read_text())['pages']
        ss=[r for r in rows if r['group']==g]
        if any(sum(np.diff(r['order'])==1)!=old[r['doc']]['combined'] for r in ss):
            raise ValueError('S02 mismatch')
        print(g,len(ss),sum(len(r['order']) for r in ss),sum(all(np.diff(r['order'])==1) for r in ss))


if __name__=='__main__':
    run(*sys.argv[1:])
