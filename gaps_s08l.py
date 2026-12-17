"""Rebuild support masks of real S08i mosaics. Access reference images only in align()."""
import json,gzip,sys,zipfile,csv,io
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import cv2 as cv
import numpy as np
from freeze_s08i import ROOT,index,verify,maskfile,digest
from match_s08i import reference

cv.setNumThreads(1)
OUT=ROOT/'S08l'
def readrows(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def patches(job):
    source,folder,dest,r,keys=job
    g,d=r['group'],r['doc']
    file=Path(folder)/f'{g}_{d}_00.png'
    if not file.exists():
        file=Path(folder)/r['image']
    if digest(file)!=r['sha256']:
        raise ValueError('S08i image differs')
    im=cv.imread(str(file),0)
    h,w=im.shape
    support=np.zeros_like(im)
    with zipfile.ZipFile(source) as z:
        for i,geo in zip(r['order'],r['geometry']):
            m=np.load(io.BytesIO(z.read(maskfile(keys[i-1]))),allow_pickle=False)
            x=max(0,int(geo['start'])-140)
            tr=np.array(geo['affine']);tr[0,2]-=x
            window=support[:,x:x+400]
            window+=cv.warpAffine((m>0).astype('uint8'),tr,(window.shape[1],h),flags=cv.INTER_NEAREST)
    # Rounding of the per-strip affine parameters can move a few border pixels.
    if abs(int((support>0).sum())-r['area'])>30:
        raise ValueError(('support mismatch',g,d))
    support[(im!=226)&(support==0)]=1
    patches=[];coords=[];masks=[];targets=[]
    used=np.zeros_like(im)
    for pos,geo in enumerate(r['geometry'][1:],1):
        cx=int(round(geo['start']))
        for top in range(128,h-159,32):
            a=support[top:top+32,cx-18:cx+18]
            v,u=np.where(a==0)
            if not len(u):
                continue
            left=cx-18+int(np.median(u))-16
            gray=im[top:top+32,left:left+32]
            hole=(support[top:top+32,left:left+32]==0)
            if ((gray<160)&~hole).sum()<16:
                continue
            dst=used[top:top+32,left:left+32]
            target=np.zeros_like(hole)
            for y in np.flatnonzero(hole.any(1)):
                xs=np.flatnonzero(hole[y])
                l,b=xs[0],xs[-1]+1
                if (b-l==len(xs)<=8 and l>=7 and b<=25 and not dst[y,l:b].any()
                        and np.any(gray[y,l-7:b+7]<180)):
                    target[y,l:b]=True
            if target.any():
                dst[target]=1
                patches.append(gray);coords.append([pos,left,top]);masks.append(hole);targets.append(target)
    np.savez_compressed(Path(dest)/f'{g}_{d}.npz',X=np.array(patches,dtype='u1').reshape(-1,32,32),
                        M=np.array(masks,bool).reshape(-1,32,32),T=np.array(targets,bool).reshape(-1,32,32),
                        C=np.array(coords,'i4').reshape(-1,3),shape=im.shape)
    return g,d,len(coords),int(used.sum()),int((support[128:-128,128:-128]==0).sum())

def align(job):
    source,dest,g,d,ref,geometry=job
    with zipfile.ZipFile(source) as z:
        b=reference(z,ref)
    p=Path(dest)/f'{g}_{d}.npz'
    a=np.load(p)
    h,w=a['shape']
    tr=np.fromstring(geometry,sep=' ').reshape(2,3)
    tr[:,:2]*=1400/h
    tr*=len(b)/1400
    aligned=cv.warpAffine(b,tr,(int(w),int(h)),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,borderValue=255)
    ink=cv.GaussianBlur(np.clip((220-aligned.astype('f'))/160,0,1),(5,5),.85)
    scores=[];labels=[]
    for im,m,(pos,x,y) in zip(a['X'],a['M'],a['C']):
        # Only the surviving part of the mosaic is used to locate the reference.
        valid=(~m).astype('f')
        obs=np.clip((220-im.astype('f'))/160,0,1)*valid
        obs=cv.GaussianBlur(obs,(5,5),.85)*valid
        win=ink[y-24:y+56,x-24:x+56]
        numerator=cv.matchTemplate(win,obs,cv.TM_CCORR)
        den=cv.matchTemplate(win*win,valid,cv.TM_CCORR)
        sim=numerator/np.sqrt(np.maximum(den,1e-4)*max(1e-4,(obs*obs).sum()))
        j,i=np.unravel_index(sim.argmax(),sim.shape)
        tile=win[j:j+32,i:i+32]*valid
        halves=[]
        for side in (slice(0,16),slice(16,32)):
            q,t=obs[:,side],tile[:,side]
            halves.append(float((q*t).sum()/max(1e-5,np.linalg.norm(q)*np.linalg.norm(t)))
                          if ((im[:,side]<160)&~m[:,side]).sum()>=12 else 0.)
        scores.append([i-24,j-24,sim[j,i],*halves])
        labels.append(aligned[y+j-24:y+j+8,x+i-24:x+i+8])
    S=np.array(scores,'f').reshape(-1,5)
    ok=(S[:,2]>=.66)&(S[:,3:].min(1)>=.52)&(np.abs(S[:,:2]).max(1)<24)
    np.savez_compressed(p.with_suffix('.ref.npz'),Y=np.array(labels,'u1').reshape(-1,32,32),S=S,ok=ok)
    return g,d,len(ok),int(ok.sum()),int(a['T'][ok].sum())

def run(action,group,source,folder,dest):
    verify(source)
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    data=json.load(gzip.open(ROOT/'S08i/frozen.json.gz'))
    with zipfile.ZipFile(source) as z:
        look={d:(k,ref) for d,k,ref in index(z,group)}
    if action=='extract':
        jobs=[(source,folder,dest,r,look[r['doc']][0]) for r in data if r['group']==group]
        func=patches
    elif action=='align':
        jobs=[(source,dest,group,r['doc'],look[r['doc']][1],r['transform'])
              for r in readrows(ROOT/'S08i/whole.csv') if r['group']==group]
        func=align
    else:
        raise ValueError(action)
    with ProcessPoolExecutor(5) as pool:
        a=list(pool.map(func,jobs))
    print(action,group,len(a),np.sum([r[2:] for r in a],axis=0),flush=True)

if __name__=='__main__':
    run(*sys.argv[1:])
