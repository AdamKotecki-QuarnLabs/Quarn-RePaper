"""P4 reference-only registration. Does not read model scores or pair predictions."""
import argparse,csv,json,hashlib,time,concurrent.futures
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
from reference_s10an import ink,match,agree
from key_s10an import relation,box

SCALES={'original':(.29,.305,.32),'reconstructed':(.202,.212,.223)}
def transforms(a,b):
    s=cv2.SIFT_create(nfeatures=5000,contrastThreshold=.015)
    ka,da=s.detectAndCompute(a,None);kb,db=s.detectAndCompute(b,None)
    matches=[m for m,n in cv2.BFMatcher().knnMatch(da,db,k=2) if m.distance<.8*n.distance]
    X=np.float32([ka[m.queryIdx].pt for m in matches]);Y=np.float32([kb[m.trainIdx].pt for m in matches]);out=[]
    cv2.setRNGSeed(522)
    for _ in range(20):
        if len(X)<5:break
        M,mask=cv2.estimateAffinePartial2D(X,Y,method=cv2.RANSAC,ransacReprojThreshold=4,maxIters=10000)
        if M is None:break
        q=mask.ravel().astype(bool);k=int(q.sum())
        if k>=12 and .67<=np.linalg.norm(M[:,0])<=.72:
            out.append(dict(matrix=M.tolist(),inliers=k,bbox=[X[q].min(0).tolist(),X[q].max(0).tolist()]))
        X,Y=X[~q],Y[~q]
    return out

def init(folder,a,b,groups):
    global FOLDER,REFS,GROUPS
    cv2.setNumThreads(1); FOLDER=folder;REFS={'original':ink(a),'reconstructed':ink(b)};GROUPS=groups

def register(r):
    im=np.asarray(Image.open(FOLDER/'pieces'/f"{r['id']}.png"));energy=float((ink(im)**2*(im[:,:,3]>=128)).sum())
    entry=dict(id=r['id'],energy=energy,agreement=None)
    if not int(r['review']) and energy>=100 and im.shape[0]>=50:
        entry.update({k:match(im,ref,SCALES[k]) for k,ref in REFS.items()})
        entry['agreement']=agree(entry['original'],entry['reconstructed'],GROUPS)
    return entry

def candidates(rows,folder):
    rr=[r for r in rows if r['agreement']]
    ims={r['id']:Image.open(folder/'pieces'/f"{r['id']}.png") for r in rr};res=[]
    for a in rr:
        for b in rr:
            if a['id']==b['id']:continue
            ia,ib=ims[a['id']],ims[b['id']];o,d=a['original'][0],a['reconstructed'][0];p,q=b['original'][0],b['reconstructed'][0]
            if p['x']<=o['x'] or q['x']<=d['x']:continue
            # individual scales in bounding boxes; mean central calibrated scales in lag transform
            g,h,lag=relation(o,p,ia,ib,.305);G,H,lag2=relation(d,q,ia,ib,.212)
            if abs(g)>2.5 or abs(G)>2.0 or min(h/.305,H/.212)<37 or abs(lag-lag2)>12:continue
            res.append(dict(src=a['id'],src_turn=o['turn'],dst=b['id'],dst_turn=p['turn'],lag=round((lag+lag2)/2,2),gap=round(g,2),recon_gap=round(G,2),overlap=round(h,2),recon_overlap=round(H,2),lag_delta=round(lag-lag2,2)))
    return sorted(res,key=lambda r:(r['src'],r['dst']))

def run(folder,refdir,out,workers):
    out.mkdir(exist_ok=True,parents=True);cv2.setNumThreads(1);start=time.monotonic()
    a=cv2.imread(str(refdir/'p4-003.jpg'));b=cv2.imread(str(refdir/'p4-004.jpg'))
    M=cv2.getRotationMatrix2D((a.shape[1]/2,a.shape[0]/2),-3.3,1)
    a=cv2.warpAffine(a,M,(a.shape[1],a.shape[0]),borderValue=(255,255,255));cv2.imwrite(str(out/'original_aligned.png'),a)
    groups=transforms(a,b);print('groups',groups,flush=True)
    rr=list(csv.DictReader((folder/'pieces.csv').open()));rows=[]
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,initializer=init,initargs=(folder,a,b,groups)) as pool:
        for i,r in enumerate(pool.map(register,rr,chunksize=4)):
            rows.append(r)
            if i%100==0:print(i,sum(bool(x['agreement']) for x in rows),round(time.monotonic()-start,1),flush=True)
    z=dict(groups=groups,rows=rows,scales=SCALES,informative=sum('original' in r for r in rows))
    (out/'registration.json').write_text(json.dumps(z,indent=2)+'\n')
    key=candidates(rows,folder);(out/'provisional_key.json').write_text(json.dumps(key,indent=2)+'\n')
    print('done',z['informative'],sum(bool(r['agreement']) for r in rows),len(key),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('refdir',type=Path);p.add_argument('out',type=Path);p.add_argument('--workers',type=int,default=3);a=p.parse_args();run(a.folder,a.refdir,a.out,a.workers)
