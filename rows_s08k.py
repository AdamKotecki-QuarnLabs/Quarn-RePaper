"""Signal from mechanical strips only. Functions here receive no document labels."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import correlate
from run_s02 import profiles, scores, chain

MODES=('main','free','line','narrow')


def describe(mask,gray):
    h,w=mask.shape
    y=np.arange(120,h-120)
    l=mask.argmax(1)
    r=w-1-mask[:,::-1].argmax(1)
    valid=(r[y]-l[y]>=34)&mask[y].any(1)
    result=[]
    for edge,d in [(l,1),(r,-1)]:
        cols=(edge[y,None]+d*np.arange(2,33)).clip(0,w-1)
        vals=gray[y[:,None],cols].astype(np.float32)
        ink=np.clip((190-vals)/145,0,1)*mask[y[:,None],cols]*valid[:,None]
        # Saturate dark strokes. Remove low frequencies over several printed lines.
        levels=np.stack([ink[:,:5].mean(1),ink[:,5:].mean(1)])
        sm=np.stack([gaussian_filter1d(levels[0],1.3),gaussian_filter1d(levels[1],5)])
        high=sm-gaussian_filter1d(sm,55,axis=1)
        active=(levels[0]>.08).mean()
        result.append((high,min(1.,active/.08)))
    return result


def connection(right,left):
    a,ar=right
    b,br=left
    cross=[]
    for u,v in zip(a,b):
        denom=float(np.linalg.norm(u)*np.linalg.norm(v))
        if denom<1e-6:
            cross.append(np.zeros(301))
        else:
            c=correlate(u,v,mode='full',method='fft')
            cross.append(c[len(v)-151:len(v)+150]/denom)
    narrow,line=cross
    bonus=.15*min(ar,br)
    joint=(narrow+line)*.5
    return dict(main=float(joint.max()+bonus),line=float(line.max()+bonus),
                narrow=float(narrow.max()+bonus),lag=int(joint.argmax())-150,
                active_a=float(ar),active_b=float(br))


def decide(values,loose=False):
    v=np.asarray(values,float)
    if len(v)<3 or not np.isfinite(v).all():
        raise ValueError('Bad candidates')
    k,j=map(int,np.argsort(v,kind='stable')[:2])
    gain=float(v[0]-v[k]); margin=float(v[j]-v[k])
    accept=margin>1e-7 and (loose or (v[0]>=.35 and gain>=.20 and margin>=.05))
    return dict(shift=k if accept else 0,best=k,base=float(v[0]),low=float(v[k]),
                gain=gain,margin=margin)


def rotated(seq,k):
    return seq[k:]+seq[:k]


def scan(samples):
    order=chain(scores([profiles(m,a) for m,a in samples])['combined'])
    features=[describe(*samples[i]) for i in order]
    joints=[connection(features[j-1][1],b[0]) for j,b in enumerate(features)]
    choices={k:decide([r['main' if k=='free' else k] for r in joints],k=='free') for k in MODES}
    return order,joints,choices
