"""Audit addresses, independently on each side, without the 32 rows being scored."""
from pathlib import Path
import gzip,json,sys,zipfile,io
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2 as cv
from gaps_s08l import ROOT,index,verify,maskfile,reference,readrows,digest
from match_s08i import save
from audit_s08l import verify_lock
cv.setNumThreads(1)
OUT=ROOT/'S08l1'
R=96

def ink(a):
    return cv.GaussianBlur(np.clip((220-a.astype('f'))/160,0,1),(5,5),.85)

def panel(source,raw,folder,row,geometry,keys,ref):
    g,d=row['group'],row['doc']
    path=raw/f'{g}_{d}_00.png'
    if not path.exists():
        path=raw/row['image']
    if digest(path)!=row['sha256']:
        raise ValueError('Bad S08i scan')
    im=cv.imread(str(path),0)
    h,w=im.shape
    owner=np.zeros_like(im)
    with zipfile.ZipFile(source) as z:
        b=reference(z,ref)
        for pos,(i,geo) in enumerate(zip(row['order'],row['geometry']),1):
            m=np.load(io.BytesIO(z.read(maskfile(keys[i-1]))),allow_pickle=False)
            x=max(0,int(geo['start'])-140)
            tr=np.array(geo['affine']);tr[0,2]-=x
            win=owner[:,x:x+400]
            mask=cv.warpAffine((m>0).astype('uint8'),tr,(win.shape[1],h),flags=cv.INTER_NEAREST)
            win[mask>0]=pos
    tr=np.fromstring(geometry,sep=' ').reshape(2,3)
    tr[:,:2]*=1400/h
    tr*=len(b)/1400
    aligned=cv.warpAffine(b,tr,(w,h),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP,borderValue=255)
    return im,owner,aligned

def locate(obs,valid,win):
    # NCC with an explicit support mask. The queried rows cannot vote.
    v=valid.astype('f'); v[92:132]=0
    count=int(((obs<160)&(v>0)).sum())
    if count<60:
        return (0,0,0.,0.,count,False)
    u=ink(obs)*v
    num=cv.matchTemplate(win,u,cv.TM_CCORR)
    den=cv.matchTemplate(win*win,v,cv.TM_CCORR)
    sim=num/np.sqrt(np.maximum(den,1e-4)*max(1e-4,(u*u).sum()))
    j,i=map(int,np.unravel_index(sim.argmax(),sim.shape))
    best=float(sim[j,i]);sim[max(0,j-7):j+8,max(0,i-7):i+8]=0
    margin=best-float(sim.max())
    dx,dy=i-R,j-R
    ok=best>=.80 and margin>=.08 and max(abs(dx),abs(dy))<R
    return dx,dy,round(best,5),round(margin,5),count,bool(ok)

def classify(a,b,old):
    if not a[-1] or not b[-1]:
        return 'unresolved'
    if max(abs(a[i]-b[i]) for i in [0,1])>8:
        return 'split'
    l,r=np.array(a[:2])-old,np.array(b[:2])-old
    if ((np.minimum(l,r)>8)|(np.maximum(l,r)<-8)).any():
        return 'displaced'
    if max(abs(l).max(),abs(r).max())<=3:
        return 'near'
    return 'uncertain'

def mainjob(job):
    source,raw,folder,row,geometry,keys,ref,good=job
    g,d=row['group'],row['doc']
    im,owner,aligned=panel(*job[:-1])
    path=folder/f'{g}_{d}.npz'
    z=dict(np.load(path));old=dict(np.load(path.with_suffix('.ref.npz')))
    image=cv.copyMakeBorder(ink(aligned),R,R,R,R,cv.BORDER_CONSTANT,value=0)
    rows=[]
    for n in np.flatnonzero(old['ok']):
        pos,x,y=map(int,z['C'][n])
        orig=old['S'][n,:2].astype(int)
        u,v=orig
        assert np.array_equal(im[y:y+32,x:x+32],z['X'][n])
        assert np.array_equal(aligned[y+v:y+v+32,x+u:x+u+32],old['Y'][n])
        sides=[]
        for l,p in [(x-49,pos),(x+25,pos+1)]:
            if l<0 or l+56>im.shape[1]:
                sides.append((0,0,0.,0.,0,False));continue
            obs=im[y-96:y+128,l:l+56]
            valid=owner[y-96:y+128,l:l+56]==p
            win=image[y-96:y+128+2*R,l:l+56+2*R]
            sides.append(locate(obs,valid,win))
        a,b=sides
        state=classify(a,b,orig)
        dx,dy=np.rint(np.mean([a[:2],b[:2]],axis=0)).astype(int)
        context=a[-1] and b[-1] and max(abs(a[j]-b[j]) for j in [0,1])<=2
        scores=[]
        if context and pos in good:
            t=aligned[y+dy:y+dy+32,x+dx:x+dx+32]
            m=(~z['M'][n]).astype('f')
            A=ink(z['X'][n])*m;B=ink(t)*m
            for sl in [slice(0,16),slice(16,32)]:
                q,p=A[:,sl],B[:,sl]
                scores.append(float((q*p).sum()/max(1e-6,np.linalg.norm(q)*np.linalg.norm(p))))
        ok=bool(scores and min(scores)>=.65)
        rows.append(dict(group=g,doc=d,window=int(n),seam=pos,x=x,y=y,old_x=u,old_y=v,
                         **{k+'_'+name:val for k,side in zip(['left','right'],sides)
                            for name,val in zip(['x','y','score','margin','dark','ok'],side)},
                         status=state,usable=int(ok),new_x=dx if ok else '',new_y=dy if ok else '',
                         overlap_score=round(min(scores),4) if scores else '',pixels=int(z['T'][n].sum())))
    return rows

def jobs(source,raw,folder):
    raw=Path(raw);folder=Path(folder)
    data=json.load(gzip.open(ROOT/'S08i/frozen.json.gz'))
    with zipfile.ZipFile(source) as z:
        look={(g,d):(k,ref) for g in ('D2','D3') for d,k,ref in index(z,g)}
    good={}
    for s in readrows(ROOT/'S08i/strips.csv'):
        if s['next_image']=='consistent' and s['next_index_ok']=='1':
            good.setdefault((s['group'],s['doc']),set()).add(int(s['position']))
    for row,w in zip(data,readrows(ROOT/'S08i/whole.csv'),strict=True):
        k=row['group'],row['doc']
        assert k==(w['group'],w['doc'])
        yield source,raw,folder,row,w['transform'],*look[k],good.get(k,set())

def run(source,raw,folder):
    verify(source);verify_lock(Path(folder))
    args=list(jobs(source,raw,folder))
    with ProcessPoolExecutor(5) as pool:
        for group in ('D2','D3'):
            results=[x for batch in pool.map(mainjob,[a for a in args if a[3]['group']==group]) for x in batch]
            save(Path(folder)/f'{group}_audit.csv',results)
            print(group,len(results),sum(r['usable'] for r in results),flush=True)

if __name__=='__main__':
    run(*sys.argv[1:])
