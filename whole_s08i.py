"""Secondary, post-hoc geometric check. Never resample a mosaic to fit its reference."""
import sys,json,zipfile,math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2 as cv
import numpy as np
from match_s08i import reference,index,verify,digest,save

cv.setNumThreads(1)
HEIGHT=1400


def reduce_image(a):
    return cv.resize(a,(round(a.shape[1]*HEIGHT/len(a)),HEIGHT),interpolation=cv.INTER_AREA)


def similar(a,b):
    # Reciprocal correspondences between the reconstruction and the reference.
    cv.setRNGSeed(20261217)
    sift=cv.SIFT_create(nfeatures=3200)
    pa,x=sift.detectAndCompute(a,None)
    pb,y=sift.detectAndCompute(b,None)
    if min(len(pa),len(pb))<12:
        return None,0
    def pairs(x,y):
        return {(m.queryIdx,m.trainIdx) for m,n in cv.BFMatcher().knnMatch(x,y,k=2)
                if m.distance<.78*n.distance}
    hits=sorted(pairs(x,y)&{(i,j) for j,i in pairs(y,x)})
    if len(hits)<12:
        return None,0
    p=np.float32([pa[i].pt for i,j in hits])
    q=np.float32([pb[j].pt for i,j in hits])
    tr,mask=cv.estimateAffinePartial2D(p,q,method=cv.RANSAC,ransacReprojThreshold=8,maxIters=5000)
    if tr is None:
        return None,0
    keep=q[mask.ravel()>0]
    scale=np.linalg.norm(tr[:,0])
    angle=abs(math.degrees(math.atan2(tr[1,0],tr[0,0])))
    if (len(keep)<12 or np.ptp(keep[:,0])<.2*b.shape[1] or np.ptp(keep[:,1])<.05*HEIGHT
            or not .7<=scale<=1.45 or angle>10):
        return None,len(keep)
    return tr,len(keep)


def support(a,b,tr):
    y,x=np.nonzero(a<160)
    xy=np.rint(tr[:,:2]@np.array([x,y])+tr[:,2:]).astype(np.int32)
    xx,yy=xy
    valid=(xx>=0)&(xx<b.shape[1])&(yy>=0)&(yy<len(b))
    dist=cv.distanceTransform((b>=160).astype('uint8'),cv.DIST_L2,cv.DIST_MASK_PRECISE)
    ok=np.zeros(len(y),bool)
    ok[valid]=dist[yy[valid],xx[valid]]<=4.
    return int(ok.sum()),len(ok)


def compare(job):
    archive,frozen,r,ref=job
    path=frozen/r['image']
    if digest(path)!=r['sha256']:
        raise ValueError('Frozen image changed')
    a=reduce_image(cv.imread(str(path),cv.IMREAD_GRAYSCALE))
    with zipfile.ZipFile(archive) as z:
        b=reduce_image(reference(z,ref))
    tr,count=similar(a,b)
    out=dict(group=r['group'],doc=r['doc'],points=count,registered=int(tr is not None),
             ref_supported='',ref_dark='',ref_pct='',rec_supported='',rec_dark='',rec_pct='',transform='')
    if tr is not None:
        for label,(n,m) in [('ref',support(b,a,cv.invertAffineTransform(tr))),('rec',support(a,b,tr))]:
            out[label+'_supported']=n; out[label+'_dark']=m
            out[label+'_pct']=round(100*n/m,2)
        out['transform']=' '.join(f'{v:.8f}' for v in tr.flatten())
    return out


def run(archive,frozen,folder,workers=5):
    verify(archive)
    frozen=Path(frozen)
    rows=json.loads((frozen/'frozen.json').read_text())
    jobs=[]
    with zipfile.ZipFile(archive) as z:
        for g in ('D2','D3'):
            for doc,keys,ref in index(z,g):
                r=rows[len(jobs)]
                if (r['group'],r['doc'])!=(g,doc):
                    raise ValueError('Wrong pairing')
                jobs.append((archive,frozen,r,ref))
    with ProcessPoolExecutor(int(workers)) as pool:
        out=list(pool.map(compare,jobs))
    save(Path(folder)/'whole.csv',out)
    for g in ('D2','D3','all'):
        rs=[x for x in out if x['registered'] and g in ('all',x['group'])]
        print(g,len(rs),*[np.percentile([x[k] for x in rs],[0,25,50,75,100]) for k in ('ref_pct','rec_pct')])


if __name__=='__main__':
    run(*sys.argv[1:])
