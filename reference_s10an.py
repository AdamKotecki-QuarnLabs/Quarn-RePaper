"""Independent P3 registration, no access to pair prediction files."""
import argparse,csv,json,hashlib,time
from pathlib import Path
import cv2,numpy as np
from PIL import Image
# Physical scale: independent grid periods 33.4 px (original), 99 px (pieces).
# Reconstructed groups have scale .75-.79 of original (image-only SIFT registration).
SCALES={'original':(.320,.337,.354),'reconstructed':(.244,.260,.276)}

def ink(a):return np.clip((150-a[:,:,1].astype(np.float32))/115,0,1)

def group_transforms(a,b):
 s=cv2.SIFT_create(nfeatures=3000,contrastThreshold=.015);ka,da=s.detectAndCompute(a,None);kb,db=s.detectAndCompute(b,None);matches=[m for m,n in cv2.BFMatcher().knnMatch(da,db,k=2) if m.distance<.78*n.distance];X=np.float32([ka[m.queryIdx].pt for m in matches]);Y=np.float32([kb[m.trainIdx].pt for m in matches]);out=[];cv2.setRNGSeed(522)
 for _ in range(10):
  if len(X)<5:break
  M,mask=cv2.estimateAffinePartial2D(X,Y,method=cv2.RANSAC,ransacReprojThreshold=4,maxIters=10000)
  if M is None:break
  q=mask.ravel().astype(bool);k=int(q.sum());scale=float(np.linalg.norm(M[:,0]));
  if k>=12 and .70<=scale<=.85:out.append(dict(matrix=M.tolist(),inliers=k,bbox=[X[q].min(0).tolist(),X[q].max(0).tolist()]))
  X,Y=X[~q],Y[~q]
 return out

def candidates(im,ref,scale,turn):
 if turn:im=im[::-1,::-1].copy()
 h,w=im.shape[:2];shape=(max(2,round(w*scale)),max(2,round(h*scale)))
 mask=cv2.erode((im[:,:,3]>=128).astype(np.uint8),np.ones((5,5),np.uint8));m=(cv2.resize(mask.astype('f'),shape,interpolation=cv2.INTER_AREA)>.85).astype('uint8');v=cv2.resize(ink(im),shape,interpolation=cv2.INTER_AREA)*m
 if m.sum()<25 or (v*v).sum()<5 or shape[0]>=ref.shape[1] or shape[1]>=ref.shape[0]:return []
 z=cv2.matchTemplate(ref,v,cv2.TM_CCORR_NORMED,mask=m);z=np.nan_to_num(z,nan=-1,posinf=-1,neginf=-1);out=[]
 for _ in range(3):
  _,s,_,(x,y)=cv2.minMaxLoc(z);out.append(dict(score=float(s),x=x+shape[0]/2,y=y+shape[1]/2,turn=turn,scale=scale));z[max(0,y-18):y+19,max(0,x-10):x+11]=-1
 return out

def match(im,ref,scales):
 all=sorted([r for t in (0,1) for s in scales for r in candidates(im,ref,s,t)],key=lambda x:-x['score']);out=[]
 for x in all:
  if not any(x['turn']==y['turn'] and abs(x['x']-y['x'])<=10 and abs(x['y']-y['y'])<=18 for y in out):out.append(x)
 return out[:5]

def agree(a,b,groups):
 if not a or not b:return None
 p,q=a[0],b[0];margin=lambda v:v[0]['score']-(v[1]['score'] if len(v)>1 else -1)
 if p['turn']!=q['turn'] or min(p['score'],q['score'])<.62 or min(margin(a),margin(b))<.035:return None
 for j,g in enumerate(groups):
  box=np.array(g['bbox']);xy=np.array([p['x'],p['y']]);pred=np.array(g['matrix'])@np.r_[xy,1.];dist=float(np.linalg.norm(pred-[q['x'],q['y']]))
  if np.all(xy>=box[0]-55) and np.all(xy<=box[1]+55) and dist<=12:return dict(group=j,projection_error=dist,original_margin=margin(a),reconstructed_margin=margin(b))
 return None

def run(folder,refdir,out):
 cv2.setNumThreads(2);start=time.monotonic();a=cv2.imread(str(refdir/'p3-003.jpg'));b=cv2.imread(str(refdir/'p3-004.jpg'));groups=group_transforms(a,b);refs={'original':ink(a),'reconstructed':ink(b)};rows=[];info=0
 for i,r in enumerate(csv.DictReader((folder/'pieces.csv').open())):
  im=np.array(Image.open(folder/'pieces'/f"{r['id']}.png"));m=im[:,:,3]>=128;v=ink(im);energy=float((v*v*m).sum());entry=dict(id=r['id'],energy=energy)
  if energy>=100 and im.shape[0]>=50:
   info+=1;entry.update({k:match(im,ref,SCALES[k]) for k,ref in refs.items()});entry['agreement']=agree(entry['original'],entry['reconstructed'],groups)
  else:entry['agreement']=None
  rows.append(entry)
  if i%100==0:print(i,info,sum(bool(x['agreement']) for x in rows),round(time.monotonic()-start,1),flush=True)
 (out/'registration.json').write_text(json.dumps(dict(groups=groups,rows=rows,informative=info),indent=2)+'\n');print(info,sum(bool(x['agreement']) for x in rows),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('refdir',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.folder,a.refdir,a.out)
