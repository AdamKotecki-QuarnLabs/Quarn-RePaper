"""Allocate a fixed physical/lag budget to color and sparse stroke voting.
Feature extraction never loads destination labels. Each unique ID receives one
orientation and at most three lags, from the lane that first proposed it.
"""
import argparse,hashlib
from pathlib import Path
import cv2,numpy as np
from generator_s10as import projection,SETTINGS
from generator_s10at import events
from learn_s10ap import load_images
from evaluate_s10al import verify
from search_s10am import physical_order

SHARES=(0.,.25,.5,.75,1.)
BUDGETS=(12,50,100,200)

def allocate(color,vote,share,k):
    """Weighted interleaving; lane quota counts unique proposals, including fills."""
    if not 0<=share<=1 or k<0:raise ValueError('invalid allocation')
    orders=(color,vote);cursor=[0,0];count=[0,0];used=set();out=[]
    for n in range(k):
        lane=int(count[1] < (n+1)*share-1e-8)
        for l in (lane,1-lane):
            if (l==1 and share==0) or (l==0 and share==1):continue
            while cursor[l]<len(orders[l]) and orders[l][cursor[l]]//2 in used:cursor[l]+=1
            if cursor[l]==len(orders[l]):continue
            j=int(orders[l][cursor[l]]);cursor[l]+=1;count[l]+=1;used.add(j//2);out.append((j,l));break
        else:break
    return out

def profile_features(p):
    mask=p[14]>0;x=p[0][mask];pos,desc,w=events(p)
    mass=max(float(x.sum()),1e-6);gaps=np.diff(pos.astype(float))
    z=x-x.mean() if len(x) else x
    # Maximum normalized autocorrelation at nontrivial offsets; no assumed line pitch.
    den=max(float(z@z),1e-6)
    ac=max([float(z[d:]@z[:-d])/den for d in range(8,min(len(z)//2,100))] or [0.])
    return [float(x.mean()) if len(x) else 0.,len(pos)/max(mask.sum(),1),
            float(p[3:6].sum()/mass),float(p[1:3].sum()/mass),
            float(gaps.std()/max(gaps.mean(),1e-6)) if len(gaps)>1 else 0.,
            ac,float(w.mean()) if len(w) else 0.]

def score_features(s,order):
    z=s[np.asarray(order,dtype=int)] if order else np.array([])
    if len(z)<2:return [0.,0.]
    spread=max(float(np.quantile(z,.9)-np.quantile(z,.1)),1e-6)
    return [float(np.clip((z[0]-z[min(9,len(z)-1)])/spread,0,20)),
            float(np.clip((z[0]-z[min(49,len(z)-1)])/spread,0,20))]

def features(p,score,order):
    a,b=order
    overlap=len({j//2 for j in a[:50]}&{j//2 for j in b[:50]})/max(1,min(50,len(a),len(b)))
    return np.array(profile_features(p)+score_features(score[0],a)+score_features(score[1],b)+[overlap])

def load_lanes(prior,votes):
    verify(prior,'retrieval.sha256');verify(votes,'votes.sha256')
    with np.load(prior/'retrieval.npz') as z:
        ids=z['ids'];roots=z['roots'];c=list(z['modes']).index('color');cS=z['V'][c];scale=float(z['scale']);tol=float(z['tol']);cD=z['G'][c]/scale
    with np.load(votes/'votes.npz') as z:
        assert np.array_equal(ids,z['ids']) and np.array_equal(roots,z['roots']);assert scale==float(z['scale']) and tol==float(z['tol'])
        c=list(z['modes']).index('vote');vS=z['V'][c];vD=z['G'][c]/scale
    return ids,roots,np.stack((cS,vS),axis=1),np.stack((cD,vD),axis=1),scale,tol

def generate(folder,prior,votes,out,ds):
    cv2.setNumThreads(1);ids,roots,S,D,scale,tol=load_lanes(prior,votes)
    _,_,_,margin,_=SETTINGS[ds]
    need={int(i)//2 for i in roots};imgs={}
    for i,(id,a) in enumerate(load_images(folder,scale)):
        assert id==ids[i]
        if i in need:imgs[i]=a
    X=[];orders=[]
    for q,i in enumerate(roots):
        a=imgs[int(i)//2];a=a[::-1,::-1].copy() if i%2 else a
        order=[physical_order(S[q,l,:,0],i) for l in (0,1)]
        X.append(features(projection(a,True,margin),S[q,:,:,0],order))
        orders.append(order)
    out.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out/'features.npz',ids=ids,roots=roots,X=np.asarray(X))
    (out/'features.sha256').write_text(hashlib.sha256((out/'features.npz').read_bytes()).hexdigest()+'  features.npz\n')
    print(ds,len(X),np.round(np.median(X,axis=0),3))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ds',choices=SETTINGS)
    for k in ('folder','prior','votes','out'):p.add_argument(k,type=Path)
    a=p.parse_args();generate(a.folder,a.prior,a.votes,a.out,a.ds)
