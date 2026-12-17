"""Independent, position-blind comparison of strip interiors to intact images."""
from concurrent.futures import ProcessPoolExecutor
import csv, json, zipfile, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from freeze_s08i import index, verify, readstrip, digest

H=825
BANDS=7
SCALES=np.arange(84,129,4)
cv2.setNumThreads(1)


def reference(z,path):
    with Image.open(z.open(path)) as im:
        return np.array(im.convert('L'))


def ink(gray,size):
    a=cv2.resize(cv2.subtract(210,gray),size,interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(a,(3,3),.65)


def band(m,a,j,ref):
    h=len(m)
    mid=round((j+.5)*h/BANDS)
    half=round(.052*h)
    y0,y1=mid-half,mid+half
    keep=np.flatnonzero(m[y0:y1].all(0))
    if not len(keep):
        return None
    l,r=keep[0]+5,keep[-1]-4
    if r-l<24 or not m[y0:y1,l:r].all():
        return None
    patch=a[y0:y1,l:r]
    if (patch<165).sum()<60:
        return None
    low=max(0,round(mid*H/h)-195)
    high=min(H,round(mid*H/h)+195)
    region=ref[low:high]
    best=None
    allx=np.full(ref.shape[1],-1.)
    for pct in SCALES:
        scale=pct*H/(100*h)
        size=round((r-l)*scale),round((y1-y0)*scale)
        t=ink(patch,size)
        if t.std()<4:
            continue
        scores=cv2.matchTemplate(region,t,cv2.TM_CCOEFF_NORMED)
        _,score,_,(x,y)=cv2.minMaxLoc(scores)
        start=size[0]//2
        xx=allx[start:start+scores.shape[1]]
        np.maximum(xx,scores.max(axis=0),out=xx)
        if best is None or score>best[0]:
            best=(score,x+start,y+size[1]//2+low,pct)
    if best is None:
        return None
    score,x,y,pct=best
    alt=allx[abs(np.arange(len(allx))-x)>9].max()
    return dict(x=int(x),y=int(y),score=round(score,5),margin=round(float(score-alt),5),
                pct=int(pct),raw_x=float((l+r-1)/2),raw_y=mid)


def save(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader(); w.writerows(rows)


def match_page(job):
    archive,folder,r,keys,refname=job
    g,doc=r['group'],r['doc']
    rows=[]
    with zipfile.ZipFile(archive) as z:
        raw=reference(z,refname)
        ref=ink(raw,(round(raw.shape[1]*H/len(raw)),H))
        for pos,ix in enumerate(r['order']):
            m,a=readstrip(z,keys[ix-1])
            for j in range(BANDS):
                hit=band(m,a,j,ref)
                if hit is None:
                    continue
                rows.append(dict(group=g,doc=doc,pos=pos+1,strip=ix,band=j,
                                 ref_width=ref.shape[1],strip_h=len(a),**hit))
    if rows:
        save(folder/f'{g}_{doc}.csv',rows)
    print(g,doc,len(rows),flush=True)
    return len(rows)


def run(archive,frozen,folder,g,workers=6):
    verify(archive)
    if g not in ('D2','D3'):
        raise ValueError(g)
    frozen=Path(frozen); folder=Path(folder)
    data=json.loads((frozen/'frozen.json').read_text())
    rows=[r for r in data if r['group']==g]
    if len(data)!=120 or any(digest(frozen/r['image'])!=r['sha256'] for r in rows):
        raise ValueError('Frozen images')
    folder.mkdir(exist_ok=True,parents=True)
    jobs=[]
    with zipfile.ZipFile(archive) as z:
        for (doc,keys,ref),r in zip(index(z,g),rows,strict=True):
            if doc!=r['doc'] or sorted(r['order'])!=list(range(1,len(keys)+1)):
                raise ValueError('Frozen order')
            jobs.append((archive,folder,r,keys,ref))
    with ProcessPoolExecutor(int(workers)) as pool:
        print(sum(pool.map(match_page,jobs)))


if __name__=='__main__':
    run(*sys.argv[1:])
