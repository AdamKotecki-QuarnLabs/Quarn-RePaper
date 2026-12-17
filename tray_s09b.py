"""RePaper: rectify opposite faces, propose correspondences and preserve text orientation."""
from pathlib import Path
import cv2 as cv
import sys,csv,json
import numpy as np
from PIL import Image,ImageOps
cv.setNumThreads(1)
W,H=210,297
X,Y=25,30
PW,PH=W-2*X,H-2*Y
SIDE=14
CENTERS=[(13,14),(105,14),(197,14),(197,148.5),(197,283),(105,283),(13,283),(13,148.5)]
DICT=cv.aruco.getPredefinedDictionary(cv.aruco.DICT_5X5_50)
def corners(i):
    x,y=CENTERS[i%8]
    d=SIDE/2
    return np.array([[x-d,y-d],[x+d,y-d],[x+d,y+d],[x-d,y+d]],'f')

def register(img,face,ppmm=12):
    if face not in ('A','B') or not 5<=ppmm<=24:
        raise ValueError('face or scale')
    param=cv.aruco.DetectorParameters()
    param.cornerRefinementMethod=cv.aruco.CORNER_REFINE_SUBPIX
    detections,ids,_=cv.aruco.ArucoDetector(DICT,param).detectMarkers(cv.cvtColor(img,cv.COLOR_BGR2GRAY))
    base=0 if face=='A' else 8
    seen={}
    if ids is not None:
        for i,v in zip(ids.ravel(),detections):
            i=int(i)
            if base<=i<base+8:
                if i in seen:
                    raise ValueError('Duplicate marker')
                seen[i]=v.reshape(4,2)
    if len(seen)<6 or any(i+base not in seen for i in [0,2,4,6]):
        raise ValueError(f'Face {face}: require four corner tags and at least two more')
    src=np.vstack(list(seen.values()))
    dst=np.vstack([corners(i) for i in seen])
    mat,_=cv.findHomography(src,dst,0)
    if mat is None:
        raise ValueError('No transform')
    projected=cv.perspectiveTransform(src[None,:,:],mat)[0]
    error=np.linalg.norm(projected-dst,axis=1)
    if error.max()>.6:
        raise ValueError(f'Face {face}: marker error over 0.6 mm')
    # Pixel centres in crop at (X+(i+0.5)/ppmm, Y+(j+0.5)/ppmm).
    t=np.array([[ppmm,0,-X*ppmm-.5],[0,ppmm,-Y*ppmm-.5],[0,0,1.]])@mat
    crop=cv.warpPerspective(img,t,(PW*ppmm,PH*ppmm),flags=cv.INTER_LINEAR)
    pitch=[np.linalg.norm(np.roll(v,1,axis=0)-v,axis=1).mean()/SIDE for v in seen.values()]
    return crop,dict(ids=sorted(seen),max_error_mm=round(float(error.max()),4),
                     min_tag_px_per_mm=round(float(min(pitch)),2),photo_to_crop=t.tolist())

def segment(img,ppmm):
    # Assumes saturated matte blue background, light paper, no overlapping pieces.
    b,g,r=cv.split(img.astype('int16'))
    bg=(b-r>45)&(b-g>20)&(b>65)
    if bg.mean()<.15:
        raise ValueError('Blue backing not visible or too much paper')
    fg=(~bg).astype('uint8')
    pad=2*ppmm
    fg[:pad]=fg[-pad:]=0
    fg[:,:pad]=fg[:,-pad:]=0
    n,lab,stats,centers=cv.connectedComponentsWithStats(fg,connectivity=8)
    keep={};small=0
    for i in range(1,n):
        x,y,w,h,area=map(int,stats[i])
        if area<ppmm**2:
            small+=1
            continue
        clipped=(x<=pad or y<=pad or x+w>=img.shape[1]-pad or y+h>=img.shape[0]-pad)
        keep[i]=dict(box=[x,y,w,h],area=area,center=centers[i].tolist(),clipped=clipped)
    return lab,keep,small

def matches(la,a,lb,b,s):
    common=(la!=0)&(lb!=0)
    stride=int(lb.max())+1
    codes,count=np.unique(la[common].astype('int64')*stride+lb[common],return_counts=True)
    links={i:[] for i in a}
    back={j:[] for j in b}
    for v,n in zip(codes,count):
        i,j=map(int,divmod(int(v),stride))
        if i not in a or j not in b:
            continue
        ratio=n/(a[i]['area']+b[j]['area']-n)
        links[i].append((float(ratio),j))
        back[j].append((float(ratio),i))
    rows=[];taken=set()
    for i,rec in a.items():
        score,j=max(links[i],default=(0,None))
        reason='no_overlap';dist=None
        if j is not None:
            dist=float(np.linalg.norm(np.subtract(rec['center'],b[j]['center']))/s)
            if rec['clipped'] or b[j]['clipped']:
                reason='border'
            elif max(back[j])[1]!=i or len(links[i])!=1 or len(back[j])!=1:
                reason='ambiguous'
            elif dist>.5 or score<.70:
                reason='shift_or_shape'
            elif dist>.25 or score<.90:
                reason='review_alignment'
            else:
                reason='candidate'
                taken.add(j)
        rows.append(dict(a=i,b=j,overlap=round(score,4),distance_mm=round(dist,4) if j else None,decision=reason))
    for j in b.keys()-taken:
        rows.append(dict(a=None,b=j,overlap=None,distance_mm=None,decision='unpaired_B'))
    return rows

def save(path,img):
    if not cv.imwrite(str(path),img):
        raise IOError(str(path))

def run(front,back,out,ppmm=12,again=None):
    def photo(p):
        with Image.open(p) as im:
            return cv.cvtColor(np.array(ImageOps.exif_transpose(im).convert('RGB')),cv.COLOR_RGB2BGR)
    A,ga=register(photo(front),'A',ppmm)
    B,gb=register(photo(back),'B',ppmm)
    rev=cv.flip(B,1)
    la,a,sa=segment(A,ppmm)
    lb,b,sb=segment(rev,ppmm)
    rows=matches(la,a,lb,b,ppmm)
    repeat_info=None
    if again is not None:
        C,gc=register(photo(again),'A',ppmm)
        lc,c,sc=segment(C,ppmm)
        repeat=matches(la,a,lc,c,ppmm)
        stable={r['a'] for r in repeat if r['decision']=='candidate'}
        repeat_info=dict(registration=gc,stable=len(stable),components=len(c),small=sc)
        for r in rows.copy():
            if r['decision']=='candidate' and r['a'] not in stable:
                r['decision']='movement_A2'
                rows.append(dict(a=None,b=r['b'],overlap=None,distance_mm=None,decision='unpaired_B'))
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    if again is not None:
        save(out/'A2.png',C)
        with (out/'repeat.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=['a','b','overlap','distance_mm','decision'],lineterminator='\n')
            writer.writeheader()
            writer.writerows(repeat)
    save(out/'A.png',A)
    save(out/'B.png',B)
    save(out/'B_overlay_only.png',rev)
    for tag,img,lab,items in [('A',A,la,a),('B',rev,lb,b)]:
        overlay=img.copy()
        for i,v in items.items():
            x,y,w,h=v['box']
            crop=img[y:y+h,x:x+w]
            mask=lab[y:y+h,x:x+w]==i
            rgba=np.dstack((np.where(mask[:,:,None],crop,0),mask.astype('uint8')*255))
            if tag=='B':
                rgba=cv.flip(rgba,1)
            save(out/f'{tag}_{i:04d}.png',rgba)
            cv.rectangle(overlay,(x,y),(x+w-1,y+h-1),(0,128,255),2)
            cv.putText(overlay,tag+str(i),(x,max(20,y-3)),cv.FONT_HERSHEY_SIMPLEX,.6,(0,170,255),2)
        save(out/f'{tag}_positions.png',overlay)
    with (out/'pairs.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['a','b','overlap','distance_mm','decision'],lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    info=dict(A=ga,B=gb,repeat=repeat_info,px_per_mm=ppmm,components_A=len(a),components_B=len(b),
              small_A=sa,small_B=sb,candidates=sum(r['decision']=='candidate' for r in rows),
              status='review_all' if a and b else 'empty',A_positions=a,B_positions_in_A_coords=b)
    (out/'tray.json').write_text(json.dumps(info,indent=2)+'\n')
    return info

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['A','B','out']:p.add_argument(key)
    p.add_argument('--ppmm',type=int,default=12)
    p.add_argument('--again',help='optional third capture of face A after turning back')
    args=p.parse_args()
    info=run(args.A,args.B,args.out,args.ppmm,args.again)
    print({k:v for k,v in info.items() if not isinstance(v,dict)})
