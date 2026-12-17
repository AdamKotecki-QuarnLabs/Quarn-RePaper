"""First contact from the two individual masks, before painter-order compositing."""
import numpy as np
from pathlib import Path
import cv2 as cv
import sys,io,gzip,csv,zipfile,json
from concurrent.futures import ProcessPoolExecutor
from freeze_s08i import ROOT,index,maskfile,verify,digest
from match_s08i import save
from gaps_s08l import readrows
OUT=ROOT/'S08l2'
HEIGHTS=(224,32,512)

def boundary(m,geo,h):
    left=m.argmax(1);right=m.shape[1]-1-m[:,::-1].argmax(1)
    rows=np.flatnonzero(m.any(1)&(right-left>=24))[100:-100]
    slope,off=np.polyfit(rows,(left[rows]+right[rows])/2,1)
    cx=off+slope*len(m)/2
    tr=cv.getRotationMatrix2D((cx,len(m)/2),-float(np.degrees(np.arctan(slope))),1.)
    tr[0,2]+=geo['start']+geo['width']/2-cx
    tr[1,2]+=round(geo['affine'][1][2]-tr[1,2])
    x=int(geo['start'])-140; tr[0,2]-=x
    paper=cv.warpAffine(m.astype('uint8'),tr,(int(geo['width'])+280,h),flags=cv.INTER_NEAREST)
    return (x+paper.argmax(1),x+paper.shape[1]-1-paper[:,::-1].argmax(1),paper.any(1))

def first(gap,ok,y,height):
    i=y+16-height//2;j=i+height
    if i<0 or j>len(ok) or not ok[i:j].all():
        return None
    return max(0,int(gap[i:j].min()))

def page(job):
    source,folder,row,keys=job
    d=row['doc']
    path=folder/('D2_'+d+'.npz')
    z=np.load(path);h,w=z['shape']
    with zipfile.ZipFile(source) as archive:
        sides=[boundary(np.load(io.BytesIO(archive.read(maskfile(keys[i-1]))),allow_pickle=False)>0,geo,int(h))
               for i,geo in zip(row['order'],row['geometry'])]
    out=[]
    for n,(pos,x,y) in enumerate(z['C']):
        a,b=sides[pos-1:pos+1]
        gap=b[0]-a[1]-1;ok=a[2]&b[2]
        out.append(dict(doc=d,window=n,seam=int(pos),x=int(x),y=int(y),
                   **{'move'+str(k):first(gap,ok,y,k) for k in HEIGHTS}))
    return out

def freeze(source,folder):
    verify(source)
    with zipfile.ZipFile(source) as z:
        lookup={d:k for d,k,_ in index(z,'D2')}
    rows=json.load(gzip.open(ROOT/'S08i/frozen.json.gz'))
    jobs=[(source,Path(folder),r,lookup[r['doc']]) for r in rows if r['group']=='D2']
    with ProcessPoolExecutor(5) as pool:
        moves=[r for group in pool.map(page,jobs) for r in group]
    assert len(moves)==9542
    out=OUT/'moves.csv.gz'
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=moves[0],lineterminator='\n');writer.writeheader();writer.writerows(moves)
    out.write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
    print(digest(out),len(moves))

def summarize(rows,scope,height):
    x=np.array([p['target'] for p in rows]);v=np.array([p['move'] for p in rows])
    old=abs(x);new=abs(x-v)
    return dict(scope=scope,height=height,windows=len(rows),moved=int((v>0).sum()),
                improved=int((old>new).sum()),worse=int((old<new).sum()),
                equal_moved=int(((old==new)&(v>0)).sum()),
                mae_before=round(float(old.mean()),5),mae_after=round(float(new.mean()),5),
                total_gain=int((old-new).sum()))

def assess():
    with gzip.open(OUT/'moves.csv.gz','rt') as f:
        moves={(r['doc'],r['window']):r for r in csv.DictReader(f)}
    good={(r['doc'],r['position']) for r in readrows(ROOT/'S08i/strips.csv')
          if r['group']=='D2' and r['next_image']=='consistent' and r['next_index_ok']=='1'}
    with gzip.open(ROOT/'S08l1/D2_audit.csv.gz','rt') as f:
        rows=[r for r in csv.DictReader(f) if r['left_ok']==r['right_ok']=='True'
              and abs(int(r['left_y'])-int(r['right_y']))<=2 and (r['doc'],r['seam']) in good]
    out=[];items=[]
    for k in HEIGHTS:
        cases=[]
        for r in rows:
            m=moves[r['doc'],r['window']]
            assert all(m[key]==r[key] for key in ('x','y','seam'))
            val=m['move'+str(k)]
            if val=='':
                continue
            t=int(r['left_x'])-int(r['right_x'])
            v=int(val)
            cases.append(dict(doc=r['doc'],window=r['window'],height=k,target=t,move=v,
                              before=abs(t),after=abs(t-v)))
        items+=cases
        main=[p for p in cases if p['doc']!='D002']
        out.append(summarize(main,'primary',k))
        out.append(summarize([p for p in main if p['move']],'moved',k))
        for d in sorted(set(p['doc'] for p in cases)):
            out.append(summarize([p for p in cases if p['doc']==d],d,k))
    save(OUT/'seat.csv',out)
    buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=items[0],lineterminator='\n')
    w.writeheader();w.writerows(items)
    (OUT/'cases.csv.gz').write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))

if __name__=='__main__':
    {'freeze':freeze,'assess':assess}[sys.argv[1]](*sys.argv[2:])
