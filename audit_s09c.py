"""Reopen the accepted error on physical strips and locate the original independently."""
from context_s08l1 import jobs,panel
from profiles_s09c import np,OUT,zipfile,readstrip,gzip,sys,Path,read
import cv2 as cv
import csv

def panels(source,raw,folder):
    errors=[r for r in read(OUT/'decisions.csv') if r['mode']=='five' and r['shift']=='0' and r['accepted']=='1' and r['rank']!='1']
    assert len(errors)==1
    e=errors[0]
    d=e['doc']
    i,y=int(e['pos'])-1,int(e['y'])
    job=next(j for j in jobs(source,raw,folder) if j[3]['group']=='D3' and j[3]['doc']==d)
    row,keys=job[3],job[5]
    im,owner,al=panel(*job[:-1])
    with gzip.open(OUT.parent/'S08l1/D3_audit.csv.gz','rt') as f:
        r=next(t for t in csv.DictReader(f) if t['doc']==d and int(t['seam'])==i+1 and int(t['y'])+16==y)
    assert r['usable']=='1' and r['status']=='near'
    x=int(r['x'])+16
    dx,dy=int(r['new_x']),int(r['new_y'])
    with zipfile.ZipFile(source) as z:
        def piece(j):
            m,img=readstrip(z,keys[row['order'][j]-1])
            geo=row['geometry'][j]
            tr=np.array(geo['affine'])
            tr[:,2]-=[geo['start']-40,y-147]
            def warp(a):
                return cv.warpAffine(a,tr,(170,295),flags=cv.INTER_NEAREST)
            return warp(m.astype('uint8')),warp(img)
        pieces=[piece(j) for j in range(len(keys))]
    valid=[j for j,(m,_) in enumerate(pieces) if j!=i and m[118:177].any(1).all()]
    ids=np.random.default_rng([1712,int(d[1:]),i,y]).permutation(valid)
    assert len(ids)==int(e['choices']) and ids[int(e['key'])]==i+1
    wrong=ids[int(e['pred'])]
    assert (d,i+1,wrong+1,x,y,dx,dy)==('D077',7,12,622,2160,22,10)
    def crop(j,right):
        mask,img=pieces[j]
        edge=round(float(np.median((mask.shape[1]-1-mask[:,::-1].argmax(1)) if right else mask.argmax(1))))
        sl=slice(edge-70,edge+10) if right else slice(edge-9,edge+71)
        return np.where(mask[:,sl],img[:,sl],196)
    def pair(j):
        return np.hstack((crop(i,True),np.full((295,2),90,np.uint8),crop(j,False)))
    ref=al[y+dy-147:y+dy+148,x+dx-81:x+dx+81]
    return pair(wrong),pair(i+1),ref

if __name__=='__main__':
    a,b,c=panels(*map(Path,sys.argv[1:4]))
    assert cv.imwrite(sys.argv[4],np.hstack([a,b,c]))
