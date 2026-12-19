"""Reference-only calibration: original and inverse-warped partial reconstruction.
No pair retrieval or predictions. All locations in original reference coordinates.
"""
import argparse,csv,json,hashlib,time
from pathlib import Path
import cv2,numpy as np
from PIL import Image
PAGES=(6,7,8)
SCALES=tuple(np.arange(.24,.461,.025).round(3))
SEED=51082
DOWNSAMPLE=.6
MIN_ENERGY=100
def ink(a): return np.clip((150-a[...,1].astype(np.float32))/115,0,1)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load_refs(folder,cal,out):
    refs={}
    for p in PAGES:
        a,b=[cv2.imread(str(folder/f'page{p}-{i:03}.jpg')) for i in (3,4)]
        M=np.array(cal[str(p)]['groups'][0]['matrix']); h,w=a.shape[:2]
        paper=((b[...,1].astype(float)-b[...,0]>20)&(b[...,2].astype(float)-b[...,0]>20)).astype(np.uint8)
        paper=cv2.morphologyEx(paper,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        r=cv2.warpAffine(b,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
        m=cv2.warpAffine(paper,M,(w,h),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
        cv2.imwrite(str(out/f'aligned_{p}.jpg'),r)
        for k,img,mask in [('original',a,np.ones((h,w),np.uint8)),('reconstructed',r,m)]:
            v=ink(img)*mask
            refs[p,k]=(cv2.resize(v,None,fx=DOWNSAMPLE,fy=DOWNSAMPLE,interpolation=cv2.INTER_AREA),cv2.resize(mask.astype('f'),None,fx=DOWNSAMPLE,fy=DOWNSAMPLE,interpolation=cv2.INTER_AREA))
    return refs
def candidates(im,ref,scale,turn):
    if turn:im=im[::-1,::-1].copy()
    h,w=im.shape[:2]; sz=(max(2,round(w*scale*DOWNSAMPLE)),max(2,round(h*scale*DOWNSAMPLE)))
    m=cv2.erode((im[...,3]>=128).astype(np.uint8),np.ones((5,5),np.uint8))
    m=(cv2.resize(m.astype('f'),sz,interpolation=cv2.INTER_AREA)>.8).astype(np.uint8)
    v=cv2.resize(ink(im),sz,interpolation=cv2.INTER_AREA)*m
    if m.sum()<25 or (v*v).sum()<2:return []
    z=cv2.matchTemplate(ref[0],v,cv2.TM_CCORR_NORMED,mask=m)
    z=np.nan_to_num(z,nan=-1,posinf=-1,neginf=-1);z[(z>1.001)|(z<0)]=-1
    # Mask coverage checked at maxima; suppress local duplicate positions.
    result=[]
    for _ in range(12):
        _,s,_,(x,y)=cv2.minMaxLoc(z)
        if s<.45:break
        z[max(0,y-11):y+12,max(0,x-6):x+7]=-1
        coverage=float((ref[1][y:y+sz[1],x:x+sz[0]]*m).sum()/m.sum())
        if coverage<.82:continue
        result.append(dict(score=float(s),x=(x+sz[0]/2)/DOWNSAMPLE,y=(y+sz[1]/2)/DOWNSAMPLE,scale=float(scale),turn=turn,coverage=coverage))
        if len(result)==2:break
    return result
def top(values):
    out=[]
    for x in sorted(values,key=lambda r:-r['score']):
        if any(x['page']==y['page'] and x['turn']==y['turn'] and abs(x['x']-y['x'])<=10 and abs(x['y']-y['y'])<=18 for y in out):continue
        out.append(x)
        if len(out)==3:break
    return out
def agree(a,b):
    if len(a)<2 or len(b)<2:return None
    p,q=a[0],b[0]; margins=[v[0]['score']-v[1]['score'] for v in (a,b)]
    dist=float(np.hypot(p['x']-q['x'],p['y']-q['y']))
    if p['page']!=q['page'] or p['turn']!=q['turn'] or min(p['score'],q['score'])<.62 or min(margins)<.035 or dist>12:return None
    return dict(group=f"P5-page{p['page']-5}",projection_error=dist,margins=margins)
def run(folder,refdir,calfile,out,n):
    cv2.setNumThreads(1);out.mkdir(exist_ok=True,parents=True)
    cal=json.loads(calfile.read_text());refs=load_refs(refdir,cal,out)
    rows=[r for r in csv.DictReader((folder/'pieces.csv').open()) if not int(r['review'])]
    rng=np.random.default_rng(SEED);order=rng.permutation(len(rows));result=[];start=time.monotonic()
    for i in order:
        r=rows[i];im=np.array(Image.open(folder/'pieces'/f"{r['id']}.png"))
        energy=float((ink(im)**2*(im[...,3]>=128)).sum())
        if energy<MIN_ENERGY or im.shape[0]<50:continue
        a=dict(id=r['id'],energy=energy)
        for view in ('original','reconstructed'):
            a[view]=top([dict(page=p,**x) for p in PAGES for s in SCALES for t in (0,1) for x in candidates(im,refs[p,view],s,t)])
        a['agreement']=agree(a['original'],a['reconstructed']);result.append(a)
        if len(result)%5==0:print(len(result),sum(bool(x['agreement']) for x in result),round(time.monotonic()-start,1),flush=True)
        if len(result)>=n:break
    (out/'pilot.json').write_text(json.dumps(dict(seed=SEED,scales=list(SCALES),downsample=DOWNSAMPLE,rows=result),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','refdir','calfile','out'):p.add_argument(k,type=Path)
    p.add_argument('--n',type=int,default=80);a=p.parse_args();run(a.folder,a.refdir,a.calfile,a.out,a.n)
