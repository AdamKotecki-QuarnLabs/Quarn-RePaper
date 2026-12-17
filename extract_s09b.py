"""Read each source strip in isolation. No mosaics, templates or original pages."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
import cv2 as cv
import sys,zipfile,json,gzip,csv
from freeze_s08i import index,verify,readstrip
from edges_s09a import read
OUT=Path(__file__).parent/'docs/S09b'
cv.setNumThreads(1)

def edge(m,im,geo,h):
    left=m.argmax(1);right=m.shape[1]-1-m[:,::-1].argmax(1)
    rows=np.flatnonzero(m.any(1)&(right-left>=24))[100:-100]
    slope,off=np.polyfit(rows,(left[rows]+right[rows])/2,1)
    cx=off+slope*len(m)/2
    tr=cv.getRotationMatrix2D((cx,len(m)/2),-float(np.degrees(np.arctan(slope))),1.)
    tr[0,2]+=geo['start']+geo['width']/2-cx
    tr[1,2]+=round(geo['affine'][1][2]-tr[1,2])
    tr[0,2]-=int(geo['start'])-140
    size=(int(geo['width'])+280,h)
    paper=cv.warpAffine(m.astype('uint8'),tr,size,flags=cv.INTER_NEAREST)>0
    gray=cv.warpAffine(im,tr,size,flags=cv.INTER_NEAREST,borderValue=255)
    profiles=[]
    for sign,x in [(1,paper.argmax(1)),(-1,size[0]-1-paper[:,::-1].argmax(1))]:
        j=np.clip(x[:,None]+sign*np.arange(2,15),0,size[0]-1)
        i=np.arange(h)[:,None]
        ink=np.where(paper[i,j],np.clip((222.-gray[i,j])/160.,0,1),0)
        profiles.append(np.vstack([x,ink[:,:3].mean(1),ink[:,3:7].mean(1),ink[:,7:].mean(1)]))
    return profiles,paper.any(1)

def page(job):
    archive,folder,row,keys,cand=job
    group,d=row['group'],row['doc']
    with np.load(Path(folder)/(group+'_'+d+'.npz')) as z:
        h=int(z['shape'][0])
    with zipfile.ZipFile(archive) as z:
        sides=[edge(*readstrip(z,keys[k-1]),geo,h) for k,geo in zip(row['order'],row['geometry'])]
    out=[]
    for r in cand:
        pos,y=int(r['pos'])-1,int(r['y'])
        sl=slice(y-29,y+30)
        ok=[i for i,(_,v) in enumerate(sides) if i!=pos and v[sl].all()]
        ids=np.random.default_rng([1712,int(d[1:]),pos,y]).permutation(ok)
        assert len(ids)==int(r['choices']) and sides[pos][1][sl].all()
        def get(i,k):
            p=sides[i][0][k][:,sl].copy()
            q=gaussian_filter1d(p[0],1)
            p[0]=q-q.mean()
            return p.astype('f')
        out.append((d,pos+1,y,get(pos,1),np.stack([get(i,0) for i in ids]),ids.tolist().index(pos+1)))
    return out

def run(archive,folder,work):
    verify(archive)
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:
        geo=json.load(f)
    for g,file in [('D2','d2_windows'),('D3','d3_ranks')]:
        with zipfile.ZipFile(archive) as z:
            lookup={d:k for d,k,_ in index(z,g)}
        ref=read(OUT.parent/'S09a'/(file+'.csv'))
        windows={}
        for r in ref:
            windows.setdefault(r['doc'],[]).append(r)
        jobs=[(archive,folder,r,lookup[r['doc']],windows[r['doc']]) for r in geo if r['group']==g and r['doc'] in windows]
        with ProcessPoolExecutor(4) as pool:
            result=[p for seq in pool.map(page,jobs) for p in seq]
        assert [(d,p,y) for d,p,y,*_ in result]==[(r['doc'],int(r['pos']),int(r['y'])) for r in ref]
        a=np.stack([r[3] for r in result])
        b=np.concatenate([r[4] for r in result])
        counts=np.array([len(r[4]) for r in result])
        offset=np.r_[0,counts.cumsum()[:-1]]
        truth=offset+np.array([r[5] for r in result])
        np.savez(work/(g+'.npz'),a=a,b=b,counts=counts,offset=offset)
        np.save(work/(g+'_truth.npy'),truth)
        print(g,a.shape,b.shape,flush=True)
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
