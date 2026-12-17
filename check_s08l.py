"""Audit masks against unrounded S08i strip rotations. Exploratory confidence thresholds."""
import io,sys,zipfile,json,gzip
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2 as cv
from gaps_s08l import ROOT,OUT,maskfile,index,verify
from audit_s08l import report,counts,verify_lock,save

def verify_page(job):
    source,folder,r,keys=job
    g,d=r['group'],r['doc']
    z=np.load(folder/f'{g}_{d}.npz')
    T=z['T']
    h,w=z['shape']
    hits=np.zeros((h,w),np.uint8)
    with zipfile.ZipFile(source) as archive:
        for i,geo in zip(r['order'],r['geometry']):
            m=np.load(io.BytesIO(archive.read(maskfile(keys[i-1]))),allow_pickle=False)>0
            l=m.argmax(1);right=m.shape[1]-1-m[:,::-1].argmax(1)
            rows=np.flatnonzero(m.any(1)&(right-l>=24))[100:-100]
            slope,off=np.polyfit(rows,(l[rows]+right[rows])/2,1)
            cx=off+slope*len(m)/2
            tr=cv.getRotationMatrix2D((cx,len(m)/2),-float(np.degrees(np.arctan(slope))),1.)
            tr[0,2]+=geo['start']+geo['width']/2-cx
            tr[1,2]+=round(geo['affine'][1][2]-tr[1,2])
            x=max(0,int(geo['start'])-140)
            tr[0,2]-=x
            a=hits[:,x:x+400]
            a+=cv.warpAffine(m.astype('uint8'),tr,(a.shape[1],h),flags=cv.INTER_NEAREST)
    contact=sum(int((hits[y:y+32,x:x+32][t]>0).sum()) for (_,x,y),t in zip(z['C'],T))
    return dict(group=g,doc=d,area_delta=int((hits>0).sum())-r['area'],
                overlap_delta=int((hits>1).sum())-r['overlap'],targets=int(T.sum()),on_paper=contact)

def run(source,folder):
    folder=Path(folder);verify(source);verify_lock(folder)
    data=json.load(gzip.open(ROOT/'S08i/frozen.json.gz'))
    with zipfile.ZipFile(source) as z:
        lookup={(g,d):k for g in ('D2','D3') for d,k,_ in index(z,g)}
    jobs=[(source,folder,r,lookup[r['group'],r['doc']]) for r in data]
    with ProcessPoolExecutor(5) as pool:
        rows=list(pool.map(verify_page,jobs))
    save(OUT/'masks.csv',rows)
    print('mask exceptions',[r for r in rows if any(r[k] for k in ('area_delta','overlap_delta','on_paper'))][:8])
    stats={}
    for f in sorted(folder.glob('D2_D???.npz')):
        z=np.load(f);r=np.load(f.with_suffix('.ref.npz'));a=np.load(f.with_suffix('.pred.npz'))
        mask=z['T']&r['ok'][:,None,None]
        y=r['Y'][mask]<160
        for method in ('direct','diffusion','both'):
            values=np.minimum(a['direct'],a['diffusion']) if method=='both' else a[method]
            for t in [.5,.9,.95]:
                stats.setdefault((method,t),[]).append(counts(values[mask]>=t,y))
    save(OUT/'selective.csv',[dict(method=m,threshold=t,**report(np.sum(v,0))) for (m,t),v in stats.items()])

if __name__=='__main__':
    run(*sys.argv[1:])
