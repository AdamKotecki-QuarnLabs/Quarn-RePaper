"""Rescore long edges from the physical DARPA scan with fixed D2 ink networks."""
from pathlib import Path
import numpy as np
from context_s09e import images,rows
from rank_s09g import OUT,write,ranking
from edges_s09a import read
import sys
def edges(im,right):
    m=im[:,:,3]>0
    red=im[:,:,2].astype(float);green=im[:,:,1].astype(float)
    paper=m&((green>=70)|(red<145))
    pos=96-paper[:,::-1].argmax(1) if right else paper.argmax(1)
    ix=(pos[:,None]+(-1 if right else 1)*np.arange(2,20)).clip(0,96)
    yy=np.arange(len(m))[:,None]
    ink=np.clip((160-red[yy,ix])/118,0,1)*paper[yy,ix]
    z=np.stack([ink[:,:4].mean(1),ink[:,4:10].mean(1),ink[:,10:].mean(1)],axis=-1)
    return np.pad(z.astype('f'),((0,512-len(im)),(0,0)))

def score(imgs,x,t,h,weights):
    import torch
    from model_s09b import net
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True)
    with np.load(weights) as w:
        models=[]
        for seed in (1712,1713,1714):
            m=net()
            m.load_state_dict({k:torch.from_numpy(w[f'{seed}_ink_{k}']) for k in m.state_dict()})
            models.append(m.eval())
    left,right=[np.stack([edges(v,s) for v in imgs]) for s in (False,True)]
    result=np.full_like(x,-np.inf)
    a,b=np.nonzero(np.isfinite(x))
    def sample(arr,k,u):
        low=np.floor(u).astype(int);v=(u-low).astype('f')[...,None]
        return (arr[k[:,None,None],low]*(1-v)+arr[k[:,None,None],low+1]*v).transpose(0,1,3,2)
    with torch.inference_mode():
        for start in range(0,len(a),512):
            i,j=a[start:start+512],b[start:start+512]
            dy=t[i,j]
            lo=np.maximum(0,dy)+53;hi=np.minimum(h[i],dy+h[j])-54
            assert np.all(hi>=lo)
            centers=np.linspace(lo,hi,3,axis=1)
            u=centers[:,:,None]+np.arange(-25,26)*4/3
            r=sample(right,i,u);l=sample(left,j,u-dy[:,None,None])
            features=np.concatenate([np.zeros((len(i),3,5,51),'f'),r,l,abs(r-l),r*l],axis=2)
            X=torch.from_numpy(np.ascontiguousarray(features.reshape(-1,17,51)))
            vals=torch.stack([m(X).flatten() for m in models]).mean(0)
            result[i,j]=vals.reshape(len(i),3).mean(1).numpy()
    return ranking(result)

def reserve(short,long):
    # Keep both the original S09d and the later S09e short-edge reservations.
    blocked={(int(r['src']),int(r['dst'])) for r in read(OUT.parent/'S09d/soft.csv')
             if int(r['rank']) and r['side'] in 'BT'}
    by={}
    for r in short:
        if r['rank']:by.setdefault(r['src'],{})[r['rank']]=r['dst']
    for r in sorted(long,key=lambda r:(r['side_rank'],-r['score'])):
        slots=by.setdefault(r['src'],{})
        r['rank']=0
        if len(slots)<5 and r['dst'] not in slots.values() and (r['src'],r['dst']) not in blocked:
            rank=next(i for i in range(1,6) if i not in slots)
            slots[rank]=r['dst'];r['rank']=rank
    return long+short
def run(folder,matrix,weights):
    imgs=images(folder)
    with np.load(matrix) as z:
        x,t,h=[z[k] for k in ('x','lag','h')]
    assert np.array_equal(h,[len(v) for v in imgs])
    base=read(OUT.parent/'S09e/auto.csv')
    short=[{k:int(v) if k in ('src','dst','turn','rank','side_rank') else v for k,v in r.items()} for r in base if r['side'] in 'BT']
    f=score(imgs,x,t,h,weights)
    for mode,s in [('replay',x),('net',f),('mixed',.5*x+.5*f)]:
        pred=reserve(short,rows(s,t,np.full_like(s,-np.inf)))
        dest=OUT/('darpa_'+mode+'.csv')
        write(dest,pred)
        if mode=='replay':
            assert dest.read_bytes()==(OUT.parent/'S09e/auto.csv').read_bytes()
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
