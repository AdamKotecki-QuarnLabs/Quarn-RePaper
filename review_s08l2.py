"""Secondary spatial check. Interior ink against an existing small reconstruction."""
import sys,json,gzip
from collections import Counter
import numpy as np
import cv2 as cv
from ends_s08l2 import OUT,parts,save,Path,digest
PDF_SHA='03b822d6dd0806abd89d08051eb14ed35f5f5c094dfb7e523d9b37d84fa8c181'
IMAGE_SHA='92b34c25f5e34b65115230ce4382d53eca6e5d9d1f4463698a081ccce385cc94'

def dark(im):
    return np.clip((196-im[:,:,2].astype('f'))/145,0,1)

def match(img,target):
    h=int(round(len(img)*.21))
    # Central 12 pixels of the 20-wide crop. Do not compare the end contours.
    p=cv.resize(dark(img)*(img[:,:,3]>0),(20,h),interpolation=cv.INTER_AREA)[:,4:16]
    ink=cv.GaussianBlur(p,(3,3),.52)
    if (ink**2).sum()<7:
        return None
    out=[]
    for a in [ink,ink[::-1,::-1]]:
        s=cv.matchTemplate(target,a,cv.TM_CCORR)
        den=cv.matchTemplate(target**2,np.ones_like(a),cv.TM_CCORR)
        out.append(2*s/(np.maximum(den,0)+(a**2).sum()))
    out=np.stack(out)
    flip,y,x=map(int,np.unravel_index(out.argmax(),out.shape));best=out.max()
    out[flip,max(0,y-9):y+10,max(0,x-6):x+7]=0
    return dict(x=x+6,y=y,h=h,flip=flip,score=round(float(best),6),margin=round(float(best-out.max()),6))

def pairs(rows):
    accepted=[r for r in rows if r['score']>=.80 and r['margin']>=.08]
    blocked=set();edges=[]
    for a in accepted:
        for b in accepted:
            if a['id']==b['id'] or b['y']<a['y'] or abs(a['x']-b['x'])>4:
                continue
            delta=b['y']-(a['y']+a['h'])
            if delta < -14:
                blocked.update([a['id'],b['id']])
            elif delta<=14:
                edges.append((a['id']+('T' if a['flip'] else 'B'),b['id']+('B' if b['flip'] else 'T')))
    tally=Counter(s for p in edges for s in p)
    return [p for p in edges if all(s[:4] not in blocked and tally[s]==1 for s in p)],blocked

def evaluate(pairs,ranks):
    results=[]
    for a,b in pairs:
        info=dict(upper=a,lower=b)
        for mode in ('shape','joint'):
            info[mode+'_down']=ranks[a][mode].index(b)+1
            info[mode+'_up']=ranks[b][mode].index(a)+1
        results.append(info)
    return results

def run(folder):
    folder=Path(folder)
    if digest(folder/'fig-002.png')!=IMAGE_SHA or digest(folder/'hall.pdf')!=PDF_SHA:
        raise ValueError('Different reference')
    target=cv.GaussianBlur(dark(cv.imread(str(folder/'fig-002.png'))),(3,3),.52)
    ranks={r['end']:r for r in json.load(gzip.open(OUT/'ends.json.gz'))}
    rows=[]
    for k,img in parts(folder):
        r=match(img,target)
        if r:
            rows.append(dict(id=k,**r))
    edges,blocked=pairs(rows)
    for r in rows:
        r['anchor']=int(r['score']>=.8 and r['margin']>=.08)
        r['blocked']=int(r['id'] in blocked)
    save(OUT/'anchors.csv',rows)
    results=evaluate(edges,ranks)
    save(OUT/'pairs.csv',results)
    print(len(rows),sum(r['anchor'] for r in rows),blocked,len(results))
    for mode in ['shape','joint']:
        p=np.array([[r[mode+'_'+k] for k in ('down','up')] for r in results])
        print(mode,np.median(p),[(j,(p<=j).sum(),(p.max(1)<=j).sum()) for j in (1,5,10)])
if __name__=='__main__':
    run(sys.argv[1])
