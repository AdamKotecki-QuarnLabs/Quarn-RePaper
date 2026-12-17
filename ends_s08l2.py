"""Generate blind short-end rankings for physical DARPA pieces. No solution is read."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
import cv2 as cv
from gaps_s08l import digest,readrows
from darpa_s03 import audit
from seat_s08l2 import OUT
from match_s08i import save

cv.setNumThreads(1)
def straighten(im):
    mask=im[:,:,3]>0
    y,x=np.nonzero(mask)
    axis=np.linalg.eigh(np.cov(np.stack([x,y])))[1][:,-1]
    if axis[1]<0:
        axis=-axis
    h,w=mask.shape
    c=(x.mean(),y.mean())
    tr=cv.getRotationMatrix2D(c,-np.degrees(np.arctan2(axis[0],axis[1])),1.)
    tr[:,2]+=[100-c[0],350-c[1]]
    img=cv.warpAffine(im,tr,(200,700),flags=cv.INTER_NEAREST)
    m=img[:,:,3]>0
    rows=np.flatnonzero(m.any(1))
    top,bottom=rows[0],rows[-1]+1
    mid=m[top+28:bottom-28]
    if len(mid)<36:
        return None
    good=mid.sum(1)>40
    if good.mean()<.85:
        return None
    l=mid.argmax(1)[good];r=199-mid[:,::-1].argmax(1)[good]
    width=np.median(r-l+1)
    if not 59<=width<=82 or np.ptp((r+l)/2)>24 or bottom-top>490:
        return None
    x=int(round(float(np.median((l+r)/2))))
    cut=img[top:bottom,x-48:x+49]
    if cut.shape[1]!=97 or not cut[:,:,3][:,19:78].any(0).all():
        return None
    return cut

def parts(folder):
    for r in readrows(folder/'regions.csv'):
        if int(r['review']):
            continue
        img=straighten(cv.imread(str(folder/'regions'/r['file']),-1))
        if img is not None:
            yield r['file'][:-4],img

def describe(img):
    # Both top and bottom ends are described as if pointing down.
    m=img[:,:,3]>0
    a=m[:,19:78]
    profile=gaussian_filter1d((len(a)-1-a[::-1].argmax(0)).astype(float),1)
    profile-=np.median(profile)
    # A thin horizontal notebook line is dark in red but not black in green.
    red=img[:,23:74,2].astype(float)
    green=img[:,23:74,1].astype(float)
    signal=np.mean(np.clip((220-red)/90,0,1)*(green>80)*m[:,23:74],1)
    signal[:25]=0;signal[-25:]=0
    # Position of nearest rule relative to the median short boundary, modulo pitch.
    pitch=121.
    e=np.sum(signal*np.exp(2j*np.pi*np.arange(len(signal))/pitch))
    end=np.median(len(a)-1-a[::-1].argmax(0))
    return profile,float((end-np.angle(e)*pitch/(2*np.pi))%pitch),float(abs(e)/max(1.,signal.sum()))

def costs(pieces):
    labels=[];features=[]
    for name,img in pieces:
        for tip,rot in [('B',img),('T',img[::-1,::-1])]:
            labels.append(name+tip);features.append(describe(rot))
    prof=np.stack([f[0] for f in features])
    # Match the two short profiles after rotating one piece back 180 degrees.
    D=np.full((len(prof),len(prof)),np.inf)
    for k in range(-4,5):
        a=prof[:,4:-4]
        b=prof[:,::-1][:,4+k:55+k]
        diff=a[:,None,:]+b[None,:,:]
        diff-=np.mean(diff,axis=2,keepdims=True)
        loss=np.sqrt((diff**2).mean(2))+.1*abs(k)
        D=np.minimum(D,loss)
    D=(D+D.T)/2
    phase=np.array([f[1] for f in features])
    quality=np.array([f[2] for f in features])
    delta=abs((phase[:,None]+phase[None,:]+1+60.5)%121-60.5)
    valid=np.minimum(quality[:,None],quality[None,:])>=.35
    combined=D+np.where(valid,.22*delta,6.)
    for score in [D,combined]:
        score[np.arange(len(prof))[:,None]//2==np.arange(len(prof))[None,:]//2]=np.inf
    return labels,D,combined,phase,quality

def run(folder):
    folder=Path(folder)
    audit(folder/'darpa.png')
    pieces=list(parts(folder))
    labels,D,C,phase,quality=costs(pieces)
    order=np.argsort(np.stack([D,C]),axis=2,kind='stable')
    data=[dict(end=name,phase=round(phase[i],4),quality=round(quality[i],4),
               shape=[labels[j] for j in order[0,i,:-2]],joint=[labels[j] for j in order[1,i,:-2]])
          for i,name in enumerate(labels)]
    import gzip
    p=OUT/'ends.json.gz'
    p.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    print(len(labels),np.percentile(quality,[10,50,90]),digest(p))
    for k in [0,1]:
        a=order[k,:,0]
        print('mutual',sum(a[a]==np.arange(len(a)))//2)
    save(OUT/'tips.csv',[dict(end=s,shape=labels[order[0,i,0]],joint=labels[order[1,i,0]],
                              mutual=int(order[1,order[1,i,0],0]==i)) for i,s in enumerate(labels)])

if __name__=='__main__':
    run(sys.argv[1])
