"""Exploratory long-side compatibility of DARPA shreds with unknown orientation."""
import numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
import sys
from ends_s08l2 import OUT,parts,save,readrows,digest

def edge(img,right):
    m=img[:,:,3]>0
    x=96-m[:,::-1].argmax(1) if right else m.argmax(1)
    i=np.arange(24,len(m)-24)
    valid=m[i].sum(1)>44
    j=(x[i,None]+(-1 if right else 1)*np.arange(3,10)).clip(0,96)
    vals=img[i[:,None],j]
    R=vals[:,:,2].astype(float);G=vals[:,:,1].astype(float)
    black=np.clip((143-R)/95,0,1).mean(1)
    rules=(np.clip((216-R)/88,0,1)*(G>80)).mean(1)
    profile=np.interp(i,i[valid],x[i[valid]])
    shape=profile-gaussian_filter1d(profile,10.)
    a=np.stack([gaussian_filter1d(black,2),gaussian_filter1d(shape,1.25),gaussian_filter1d(rules,1.5)])
    a[:,~valid]=0
    a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),np.array([[1.2],[1.],[1.]]))
    return np.pad(a,((0,0),(24,512-len(m)+24))).astype('f')

def run(folder):
    imgs={k+suffix:v for k,img in parts(Path(folder)) for suffix,v in [('U',img),('D',img[::-1,::-1])]}
    labels=list(imgs)
    h=np.array(list(map(len,imgs.values())))
    left,right=[fft.rfft(np.stack([edge(a,side) for a in imgs.values()]),n=1024)
                for side in [False,True]]
    lags=np.arange(-400,401)
    weights=np.array([1.,.35,.15],dtype='f')
    scores=[];shifts=[]
    for i in range(len(h)):
        spec=np.einsum('cf,ncf,c->nf',right[i],left.conj(),weights)
        cc=fft.irfft(spec,n=1024)[:,lags]
        cc[(lags[None,:]>h[i]-160)|(lags[None,:]<160-h[:,None])]=-10
        cc[(h<160)|(h[i]<160)]=-10
        cc[(np.arange(len(h))//2)==i//2]=-10
        scores.append(cc.max(1));shifts.append(lags[cc.argmax(1)])
    out=OUT/'sides.npz'
    np.savez_compressed(out,labels=labels,score=np.stack(scores).round(6),shift=np.array(shifts,'i2'),h=h)
    print(out,digest(out),min(h),max(h))

def assess():
    a=dict(np.load(OUT/'sides.npz'))
    labels=a['labels'].tolist();S=a['score'];D=a['shift']
    anchor={p['id']+('D' if p['flip']=='1' else 'U'):(int(p['x']),int(p['y']),int(p['h']))
            for p in readrows(OUT/'anchors.csv') if p['anchor']=='1' and p['blocked']=='0'}
    rows=[]
    for l,(x,y,h) in anchor.items():
        for r,(u,v,k) in anchor.items():
            overlap=min(y+h,v+k)-max(y,v)
            if 11<=u-x<=18 and overlap>=45:
                i=labels.index(l);j=labels.index(r)
                dy=int(D[i,j])
                err=round(dy*.21-(v-y),2)
                rows.append(dict(left=l,right=r,overlap=overlap,expected_y=v-y,shift=dy,
                                 error=err,lag_ok=int(abs(err)<=6),
                                 rank_right=int((S[i]>S[i,j]).sum()+1),rank_left=int((S[:,j]>S[i,j]).sum()+1),
                                 score=round(float(S[i,j]),5)))
    save(OUT/'lateral.csv',rows)
    for k in (1,5,10):
        print(k,len(rows)*2,sum(p[f]<=k for p in rows for f in ('rank_left','rank_right')),
              sum(p[f]<=k and p['lag_ok'] for p in rows for f in ('rank_left','rank_right')))
    print('both first',[p for p in rows if p['lag_ok'] and p['rank_left']==p['rank_right']==1])

if __name__=='__main__':
    {'freeze':run,'assess':assess}[sys.argv[1]](*sys.argv[2:])
