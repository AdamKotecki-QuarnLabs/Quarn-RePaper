"""One diagnostic, style-only 3-way split. Number of groups supplied externally."""
from pathlib import Path
import numpy as np
from PIL import Image
import cv2 as cv
from scipy.ndimage import label,find_objects
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits
import sys
OUT=Path(__file__).parent/'docs/S09c2'

def spans(bits):
    return [s[0].stop-s[0].start for s in find_objects(label(bits)[0])]

def describe(tile):
    # The paper mask is a filled silhouette, even where print is dark.
    paper=np.ptp(tile.astype(float),axis=2)<14
    paper=cv.erode(paper.astype('uint8'),np.ones((3,3),'uint8'),iterations=2)>0
    gray=tile.mean(2)
    dark=(gray<150)&paper
    if dark.sum()<50:return None
    h=spans(dark.any(1))
    u=[n for r in dark for n in spans(r)]
    v=[n for r in dark.T for n in spans(r)]
    stats=cv.connectedComponentsWithStats(dark.astype('uint8'))[2][1:]
    stats=stats[stats[:,4]>=4]
    def quant(x):
        return np.percentile(x if len(x) else [0],[25,50,75])
    return np.r_[quant(h),quant(u),quant(v),quant(stats[:,3]),quant(stats[:,4]),
                 dark.sum()/max(1,paper[dark.any(1)].sum()),quant(gray[dark]),np.mean(gray[dark]),
                 (gray[dark]<55).mean(),np.mean(u),np.mean(v)]

def run(folder):
    feat=[];idx=[];groups=['.']*1231
    for i in range(len(groups)):
        if i%100==0:im=np.array(Image.open(folder/f'{1+i//100:02d}.png'))
        x=i%20*75;y=i%100//20*363
        f=describe(im[y+25:y+363,x:x+75])
        if f is not None:
            idx.append(i);feat.append(f)
    x=np.array(feat)
    lo,mid,hi=np.percentile(x,[25,50,75],axis=0)
    X=np.clip((x-mid)/np.where(hi-lo>1.e-5,hi-lo,1),-3,3)
    with threadpool_limits(limits=1):
        ids=KMeans(n_clusters=3,random_state=1713,n_init=32).fit_predict(X)
    for i,k in zip(idx,ids):groups[i]='ABC'[k]
    (OUT/'style.txt').write_text(''.join(groups)+'\n')

if __name__=='__main__':run(Path(sys.argv[1]))
