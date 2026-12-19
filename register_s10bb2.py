"""Coarse-to-fine reference-only registration. No pair-model access."""
import argparse,csv,json,time,hashlib
from pathlib import Path
from multiprocessing import get_context
import cv2,numpy as np
from PIL import Image
from register_s10bb import PAGES,ink,top,agree
COARSE=.5
SCALES=(.24,.265,.29,.315,.34,.365,.39,.415,.44)
FINE_STEPS=(-.0125,0,.0125)
SEED=51083
REFS={}
FOLDER=None
def init(folder,refdir,calfile):
    global REFS,FOLDER
    FOLDER=folder;cv2.setNumThreads(1)
    cal=json.loads(calfile.read_text())
    for p in PAGES:
        a,b=[cv2.imread(str(refdir/f'page{p}-{i:03}.jpg')) for i in (3,4)]
        M=np.array(cal[str(p)]['groups'][0]['matrix']);h,w=a.shape[:2]
        paper=((b[...,1].astype(float)-b[...,0]>20)&(b[...,2].astype(float)-b[...,0]>20)).astype(np.uint8)
        paper=cv2.morphologyEx(paper,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        r=cv2.warpAffine(b,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
        m=cv2.warpAffine(paper,M,(w,h),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP)
        for k,img,mask in [('original',a,np.ones((h,w),np.uint8)),('reconstructed',r,m)]:
            v=ink(img)*mask; mask=mask.astype(np.float32)
            small=cv2.resize(v,None,fx=COARSE,fy=COARSE,interpolation=cv2.INTER_AREA)
            REFS[p,k]=(v,mask,small,small*small,cv2.resize(mask,None,fx=COARSE,fy=COARSE,interpolation=cv2.INTER_AREA))
def template(im,scale,factor):
    h,w=im.shape[:2];sz=(max(2,round(w*scale*factor)),max(2,round(h*scale*factor)))
    mask=cv2.erode((im[...,3]>=128).astype(np.uint8),np.ones((5,5),np.uint8))
    m=(cv2.resize(mask.astype('f'),sz,interpolation=cv2.INTER_AREA)>.8).astype(np.float32)
    v=cv2.resize(ink(im),sz,interpolation=cv2.INTER_AREA)*m
    if m.sum()<25 or (v*v).sum()<2:return None
    return v,m
def ncc(ref,ref2,v,m):
    numerator=cv2.matchTemplate(ref,v,cv2.TM_CCORR)
    denominator=cv2.matchTemplate(ref2,m,cv2.TM_CCORR)*float((v*v).sum())
    z=np.divide(numerator,np.sqrt(np.maximum(denominator,1e-8)),out=np.zeros_like(numerator),where=denominator>1e-6)
    return np.clip(z,0,1)
def peaks(z,mask,m,scale,turn,n=3):
    h,w=m.shape;result=[]
    for _ in range(18):
        _,s,_,(x,y)=cv2.minMaxLoc(z)
        if s<.45:break
        z[max(0,y-9):y+10,max(0,x-5):x+6]=-1
        coverage=float((mask[y:y+h,x:x+w]*m).sum()/m.sum())
        if coverage>=.82:
            result.append(dict(score=float(s),x=(x+w/2)/COARSE,y=(y+h/2)/COARSE,scale=scale,turn=turn,coverage=coverage))
            if len(result)==n:break
    return result
def refine(im,ref,proposal):
    vfull,mask=ref[:2];result=[];x,y=proposal['x'],proposal['y']
    for s in sorted(set([round(proposal['scale']+ds,4) for ds in FINE_STEPS])):
        tm=template(im,s,1)
        if tm is None:continue
        v,m=tm;h,w=v.shape;W=vfull.shape[1];H=vfull.shape[0]
        x0=max(0,round(x-w/2)-8);y0=max(0,round(y-h/2)-12)
        x1=min(W,round(x+w/2)+8);y1=min(H,round(y+h/2)+12)
        if x1-x0<w or y1-y0<h:continue
        r=vfull[y0:y1,x0:x1];mp=mask[y0:y1,x0:x1]
        z=ncc(r,r*r,v,m)
        cover=cv2.matchTemplate(mp,m,cv2.TM_CCORR)/m.sum();z[cover<.82]=-1
        _,score,_,(i,j)=cv2.minMaxLoc(z)
        if score>=.45:result.append(dict(score=float(score),x=x0+i+w/2,y=y0+j+h/2,scale=s,turn=proposal['turn'],page=proposal['page'],coverage=float(cover[j,i])))
    return result
def shortlist(values,n):
    out=[]
    for x in sorted(values,key=lambda r:-r['score']):
        if any(x['page']==y['page'] and x['turn']==y['turn'] and abs(x['x']-y['x'])<=10 and abs(x['y']-y['y'])<=18 for y in out):continue
        out.append(x)
        if len(out)==n:break
    return out
def one(row):
    path=FOLDER/'pieces'/f"{row['id']}.png";im=np.array(Image.open(path));assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    entry={'id':row['id'],'sample':row['sample'],'energy':float((ink(im)**2*(im[...,3]>=128)).sum())}
    ims=[im,im[::-1,::-1].copy()];templates={(t,s):template(a,s,COARSE) for t,a in enumerate(ims) for s in SCALES}
    for view in ('original','reconstructed'):
        fine=[];all_coarse=[]
        for p in PAGES:
            ref=REFS[p,view]; proposals=[]
            for (t,s),tm in templates.items():
                if tm is None:continue
                v,m=tm;z=ncc(ref[2],ref[3],v,m)
                proposals.extend(dict(page=p,**q) for q in peaks(z,ref[4],m,s,t))
            # Preserve competitors from each physical page, both orientation classes and scale bands.
            chosen=shortlist(proposals,6)
            for turn in (0,1):
                for lo,hi in ((.24,.29),(.315,.365),(.39,.44)):
                    chosen+=shortlist([q for q in proposals if q['turn']==turn and lo<=q['scale']<=hi],1)
            unique={(q['x'],q['y'],q['turn'],q['scale']):q for q in chosen}
            for q in unique.values():fine+=refine(ims[q['turn']],ref,q)
            all_coarse+=proposals
        entry[view]=top(fine);entry[view+'_coarse']=top(all_coarse)
    entry['agreement']=agree(entry['original'],entry['reconstructed'])
    return entry
def run(folder,refdir,calfile,pilot,out,n,workers,exclude=None):
    out.mkdir(exist_ok=True,parents=True)
    old=json.loads(pilot.read_text())['rows'];oldids={x['id'] for x in old}
    table=[r for r in csv.DictReader((folder/'pieces.csv').open()) if not int(r['review'])]
    byid={r['id']:r for r in table}
    sample=[dict(byid[x['id']],sample='repeat') for x in old]
    if exclude is not None:
        oldids.update(x['id'] for x in json.loads(exclude.read_text())['rows']);sample=[]
    # Enrich information without looking at page placement or model predictions.
    rng=np.random.default_rng(SEED);new=[]
    for i in rng.permutation(len(table)):
        r=table[i]
        if r['id'] in oldids:continue
        im=np.array(Image.open(folder/'pieces'/f"{r['id']}.png"));energy=float((ink(im)**2*(im[...,3]>=128)).sum())
        if energy>=500 and im.shape[0]>=50:new.append(dict(r,sample='new_high_ink'))
        if len(new)>=n:break
    sample+=new;start=time.monotonic();results=[]
    with get_context('fork').Pool(workers,initializer=init,initargs=(folder,refdir,calfile)) as pool:
        with (out/'results.jsonl').open('w') as f:
            for i,r in enumerate(pool.imap(one,sample,chunksize=1),1):
                results.append(r);f.write(json.dumps(r)+'\n');f.flush()
                if i%10==0 or i==len(sample):print(i,sum(bool(q['agreement']) for q in results),round(time.monotonic()-start,1),flush=True)
    (out/'registration.json').write_text(json.dumps(dict(seed=SEED,coarse=COARSE,scales=list(SCALES),fine_steps=list(FINE_STEPS),rows=results),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','refdir','calfile','pilot','out'):p.add_argument(k,type=Path)
    p.add_argument('--exclude',type=Path);p.add_argument('--n',type=int,default=160);p.add_argument('--workers',type=int,default=4);a=p.parse_args();run(a.folder,a.refdir,a.calfile,a.pilot,a.out,a.n,a.workers,a.exclude)
