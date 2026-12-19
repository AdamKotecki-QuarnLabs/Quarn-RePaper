"""Private reference-key diagnostics. Do not copy reports to prediction workspace."""
import argparse
import json
from itertools import combinations
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from intake_s10bb8 import validate

def appearance(rgb, mask, reference, transform):
    # Exclude edges to limit scanner/segmentation effects. Never replace missing pixels.
    kernel = np.ones((3, 3), np.uint8)
    interior = cv2.erode(mask.astype(np.uint8), kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)
    y, x = np.where(interior)
    if not len(x):
        return dict(samples=0, inside_fraction=None, mae=None, texture_std=None, reference_texture_std=None, ncc=None)
    pos = np.column_stack((x, y, np.ones(len(x)))) @ np.asarray(transform).T
    h, w = reference.shape[:2]
    inside = (pos[:,0]>=0)&(pos[:,0]<=w-1)&(pos[:,1]>=0)&(pos[:,1]<=h-1)
    n = int(inside.sum())
    result = dict(samples=n, inside_fraction=n/len(x), mae=None, texture_std=None, reference_texture_std=None, ncc=None)
    if not n:
        return result
    # Chunk remap to stay below OpenCV's dimension limit.
    pts = pos[inside].astype(np.float32)
    sampled = np.concatenate([cv2.remap(reference, p[:,0,None], p[:,1,None], cv2.INTER_LINEAR)[:,0,:]
                              for p in np.array_split(pts, max(1, (n+15999)//16000))]).astype(float)/255
    rgb = rgb[y[inside],x[inside]].astype(float)/255
    a = rgb @ [.299,.587,.114]; b = sampled @ [.299,.587,.114]
    sa,sb=float(a.std()),float(b.std())
    result.update(mae=float(np.abs(rgb-sampled).mean()), texture_std=sa, reference_texture_std=sb,
                  ncc=float(np.mean((a-a.mean())*(b-b.mean()))/(sa*sb)) if sa>1e-8 and sb>1e-8 else None)
    return result

def project(mask, transform):
    h,w=mask.shape
    t=np.asarray(transform,float)
    corners=np.array([[-1,-1,1],[w,-1,1],[-1,h,1],[w,h,1]])@t.T
    x,y=np.floor(corners.min(0)).astype(int)
    X,Y=np.ceil(corners.max(0)).astype(int)+1
    t=t.copy();t[:,2]-=[x,y]
    m=cv2.warpAffine(mask.astype(np.uint8),t,(int(X-x),int(Y-y)),flags=cv2.INTER_NEAREST)>0
    return (int(x),int(y),int(X),int(Y)),m

def geometry(a,b,gap=2):
    (x,y,X,Y),am=a; (u,v,U,V),bm=b
    if X+gap<u or U+gap<x or Y+gap<v or V+gap<y: return None
    # ROI around the possible contact, rather than a full page.
    l=max(x-gap,u-gap); r=min(X+gap,U+gap)
    t=max(y-gap,v-gap); z=min(Y+gap,V+gap)
    if r<=l or z<=t:return None
    def roi(box,m):
        x,y,X,Y=box
        out=np.zeros((z-t,r-l),np.uint8)
        x0,y0=max(x,l),max(y,t);x1,y1=min(X,r),min(Y,z)
        if x1>x0 and y1>y0:out[y0-t:y1-t,x0-l:x1-l]=m[y0-y:y1-y,x0-x:x1-x]
        # True contour from the full local mask, not the clipped ROI border.
        edge=m & ~cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0).astype(bool)
        e=np.zeros_like(out)
        if x1>x0 and y1>y0:e[y0-t:y1-t,x0-l:x1-l]=edge[y0-y:y1-y,x0-x:x1-x]
        return out,e
    aa,ae=roi(a[0],am);bb,be=roi(b[0],bm)
    yy,xx=np.mgrid[-gap:gap+1,-gap:gap+1];k=(xx*xx+yy*yy<=gap*gap).astype(np.uint8)
    overlap=int(np.count_nonzero(aa & bb))
    support_a=int(np.count_nonzero(ae & cv2.dilate(be,k)))
    support_b=int(np.count_nonzero(be & cv2.dilate(ae,k)))
    area=min(int(am.sum()),int(bm.sum()))
    return dict(overlap_px=overlap, overlap_fraction=overlap/area if area else None,
                support_a=support_a,support_b=support_b, contact_suggestion=min(support_a,support_b)>=5)

def audit(root,manifest,key):
    root=Path(root)
    validate(root,manifest,key)
    pages={r['id']:np.array(Image.open(root/r['path']).convert('RGB')) for r in manifest['pages']}
    pieces={r['id']:r for r in manifest['pieces']}
    by_page={i:[] for i in pages}; scores=[]
    for p in key['poses']:
        i=p['id'];page=p['page_id']
        im=np.array(Image.open(root/pieces[i]['path']))
        mask=im[:,:,3]>0
        proj=project(mask,p['transform'])
        (x,y,X,Y),m=proj; h,w=pages[page].shape[:2]
        inside=int(m[max(0,-y):max(0,min(Y,h)-y),max(0,-x):max(0,min(X,w)-x)].sum())
        scores.append(dict(id=i,page=page,**appearance(im[:,:,:3],mask,pages[page],p['transform']),
                           projected_pixels=int(m.sum()),outside_fraction=1-inside/int(m.sum()) if m.any() else None))
        by_page[page].append((i,proj))
    declared={tuple(sorted((p['a'],p['b']))) for p in key['neighbors']}
    pairs=[]; checked=set()
    for page,items in by_page.items():
        # Sweep left-to-right; only bbox-near pairs have expensive mask comparisons.
        active=[]
        for i,a in sorted(items,key=lambda q:q[1][0][0]):
            active=[(j,b) for j,b in active if b[0][2]+2>=a[0][0]]
            for j,b in active:
                g=geometry(a,b)
                if g is None:continue
                pair=tuple(sorted((i,j))); checked.add(pair)
                if pair in declared or g['contact_suggestion'] or g['overlap_px']:
                    pairs.append(dict(a=i,b=j,page=page,declared=pair in declared,**g))
            active.append((i,a))
    return dict(status='diagnostic_not_label_validation',poses=scores,pairs=pairs,
                declared_without_bbox_proximity=sorted(declared-checked),
                warning='No automatic corrections. Low texture, DPI, kerf and registration can confound scores.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('root','manifest','key','report'):p.add_argument(name,type=Path)
    a=p.parse_args()
    a.report.write_text(json.dumps(audit(a.root,json.loads(a.manifest.read_text()),json.loads(a.key.read_text())),indent=2,allow_nan=False)+'\n')
