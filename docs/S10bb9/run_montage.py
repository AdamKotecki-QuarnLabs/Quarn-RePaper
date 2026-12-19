"""Technical same-image controls; not a benchmark of reconstruction."""
import argparse,hashlib,json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from audit_intake_s10bb9 import appearance,project,geometry

p=argparse.ArgumentParser();p.add_argument('mask',type=Path);p.add_argument('rgb',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
protocol=Path(__file__).with_name('protocol.json')
spec=json.loads(protocol.read_text())
mask=np.array(Image.open(a.mask).convert('L'))>spec['mask_threshold']
ref=np.array(Image.open(a.rgb).convert('RGB'))
assert mask.shape==ref.shape[:2]
n,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8),connectivity=4)
pieces=[]
for i in range(1,n):
    x,y,w,h,area=map(int,stats[i])
    if area>20:pieces.append((i,x,y,ref[y:y+h,x:x+w],labels[y:y+h,x:x+w]==i))
rows=[]
def measure(kind,target,source,T):
    i,x,y,r,m=source
    rows.append(dict(kind=kind,target=target[0],source=i,transform=T,**appearance(r,m,ref,T)))
for target in pieces:
    i,x,y,r,m=target
    measure('exact',target,target,[[1,0,x],[0,1,y]])
    for dx,dy in spec['translations_px']:measure('shift',target,target,[[1,0,x+dx],[0,1,y+dy]])
    h,w=m.shape
    measure('rotation',target,target,[[-1,0,x+w-1],[0,-1,y+h-1]])
    for source in pieces:
        if source[0]!=i:measure('wrong_id',target,source,[[1,0,x],[0,1,y]])
summary={}
for kind in ('exact','shift','rotation','wrong_id'):
    v=[r for r in rows if r['kind']==kind];mae=[r['mae'] for r in v if r['mae'] is not None];ncc=[r['ncc'] for r in v if r['ncc'] is not None]
    summary[kind]=dict(count=len(v),mae_available=len(mae),mae_positive=sum(k>0 for k in mae),mae_quantiles=np.quantile(mae,[0,.25,.5,.75,1]).tolist(),ncc_available=len(ncc),ncc_median=float(np.median(ncc)) if ncc else None,partial_coverage=sum(r['inside_fraction']!=1 for r in v))
a.out.write_text(json.dumps(dict(protocol_sha256=hashlib.sha256(protocol.read_bytes()).hexdigest(),input_sha256={k.name:hashlib.sha256(k.read_bytes()).hexdigest() for k in (a.mask,a.rgb)},pieces=len(pieces),summary=summary,rows=rows,accepted_new_pairs=0),indent=2,allow_nan=False)+'\n')
