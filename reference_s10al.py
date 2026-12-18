"""Independent partial P2 reference: image registration, no pair predictions."""
import argparse,csv,json,hashlib
from pathlib import Path
import cv2,numpy as np
from PIL import Image
# Coordinates from source image page bounding rectangles, not fitted to pair predictions.
BOXES={'official':(15,86,438,633),'duke':(24,36,564,724)}
SCALES={'official':(.124,.132,.140),'duke':(.153,.166,.178)}

def ink(rgb):
 return np.clip((165-rgb[:,:,1].astype(np.float32))/125,0,1)

def candidates(im,ref,scale):
 h,w=im.shape[:2];shape=(max(2,round(w*scale)),max(2,round(h*scale)))
 mask=(im[:,:,3]>0).astype(np.uint8);mask=cv2.erode(mask,np.ones((5,5),np.uint8));m=(cv2.resize(mask.astype(np.float32),shape,interpolation=cv2.INTER_AREA)>.85).astype(np.uint8)
 v=cv2.resize(ink(im),shape,interpolation=cv2.INTER_AREA)*m
 if h<35 or m.sum()<25 or (v*v).sum()<2 or shape[0]>=ref.shape[1] or shape[1]>=ref.shape[0]:return []
 z=cv2.matchTemplate(ref,v,cv2.TM_CCORR_NORMED,mask=m);z=np.nan_to_num(z,nan=-1,posinf=-1,neginf=-1);out=[]
 for _ in range(3):
  _,s,_,(x,y)=cv2.minMaxLoc(z);out.append((float(s),float(x+shape[0]/2),float(y+shape[1]/2)));z[max(0,y-16):y+17,max(0,x-10):x+11]=-1
 return out

def match(im,ref,scales):
 out=[]
 for turn in (0,1):
  a=im if turn==0 else im[::-1,::-1].copy()
  for scale in scales:
   for s,x,y in candidates(a,ref,scale):out.append(dict(score=s,x=x,y=y,turn=turn,scale=scale))
 if not out:return None
 out.sort(key=lambda a:-a['score']);b=out[0];other=next((x for x in out[1:] if x['turn']!=b['turn'] or abs(x['x']-b['x'])>12 or abs(x['y']-b['y'])>18),{'score':-1});b['margin']=b['score']-other['score'];return b

def agree(a,b):
 if a is None or b is None:return False
 return a['turn']==b['turn'] and a['score']>=.55 and b['score']>=.55 and a['margin']>=.035 and b['margin']>=.035 and abs(a['x']/423-b['x']/540)<=.025 and abs(a['y']/547-b['y']/688)<=.025

def run(folder):
 refs={k:ink(np.array(Image.open(folder/('solution.png' if k=='official' else 'duke.jpg')).convert('RGB').crop(box))) for k,box in BOXES.items()};rows=list(csv.DictReader((folder/'pieces.csv').open()));out=[];cv2.setNumThreads(2)
 for i,r in enumerate(rows):
  im=np.array(Image.open(folder/'pieces'/f"{r['id']}.png"));matches={k:match(im,v,SCALES[k]) for k,v in refs.items()};out.append(dict(id=r['id'],**matches,accepted=agree(matches['official'],matches['duke'])))
  if i%50==0:print(i,flush=True)
 (folder/'registration.json').write_text(json.dumps(out,indent=2)+'\n');print('accepted',sum(r['accepted'] for r in out),'of',len(out))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);run(p.parse_args().folder)
