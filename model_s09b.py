"""Matched physical ablation with one-way candidates, anonymous profiles and frozen weights."""
from pathlib import Path
import numpy as np
from cnn_s09a import inputs,torch,nn
from extract_s09b import OUT
import hashlib,sys,json,csv
SEEDS=(1712,1713,1714)
MODES=('shape','ink','both')
CONDITIONS=('clean','shared','independent','shuffle')
def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def net():
    return nn.Sequential(nn.Conv1d(17,24,5,padding=2),nn.SiLU(),
                         nn.Conv1d(24,16,5,padding=2),nn.SiLU(),
                         nn.Conv1d(16,12,3,padding=1),nn.SiLU(),
                         nn.AdaptiveAvgPool1d(1),nn.Flatten(),nn.Linear(12,1))

def features(a,b):
    shape=inputs(a[:,0],-b[:,0,::-1])[1]
    l=a[:,1:,4:-4]
    r=b[:,1:,4:-4]
    ink=np.concatenate([l,r,abs(l-r),l*r],axis=1)
    return torch.from_numpy(np.concatenate([shape,ink],axis=1))

def select(x,mode):
    if mode=='both':
        return x
    z=x.clone()
    if mode=='ink':
        z[:,:5]=0
    elif mode=='shape':
        z[:,5:]=0
    else:
        raise ValueError(mode)
    return z

def load(work,g):
    with np.load(work/(g+'.npz')) as z:
        return [z[k] for k in ('a','b','counts','offset')]

def fit(work):
    a,b,n,offset=load(work,'D2')
    truth=np.load(work/'D2_truth.npy')
    assert len(truth)==2415 and ((truth>=offset)&(truth<offset+n)).all()
    pos=features(a,b[truth])
    arr={}
    log=[]
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        torch.manual_seed(seed)
        models=[net() for mode in MODES]
        for m in models[1:]:
            m.load_state_dict(models[0].state_dict())
        optim=[torch.optim.AdamW(m.parameters(),lr=.004) for m in models]
        for epoch in range(12):
            neg=offset+(truth-offset+rng.integers(1,n))%n
            assert np.all(neg!=truth)
            x=torch.cat([pos,features(a,b[neg])])
            y=torch.cat([torch.ones(len(a)),torch.zeros(len(a))])
            batches=torch.randperm(len(x)).split(256)
            for tag,m,opt in zip(MODES,models,optim):
                z=select(x,tag)
                total=0.
                for ix in batches:
                    loss=nn.functional.binary_cross_entropy_with_logits(m(z[ix]).flatten(),y[ix])
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                    total+=len(ix)*float(loss.detach())
                log.append(dict(seed=seed,epoch=epoch+1,mode=tag,bce=round(total/len(x),6)))
        for tag,m in zip(MODES,models):
            for k,v in m.state_dict().items():
                arr[f'{seed}_{tag}_{k}']=v.detach().numpy()
        print(seed,log[-3:],flush=True)
    save('learning.csv',log)
    np.savez_compressed(OUT/'weights.npz',**arr)

def warp(p,dy,dx):
    n=len(p)
    u=np.arange(59)[None,:]
    j=np.clip(u+dy,0,58)
    i=np.floor(j).astype(int)
    s=(j-i).astype('f')[:,None,:]
    out=(1-s)*np.take_along_axis(p,i[:,None,:],axis=2)+s*np.take_along_axis(p,np.minimum(i+1,58)[:,None,:],axis=2)
    out[:,0]+=dx
    return out

def disturb(a,b,n,o,condition):
    rng=np.random.default_rng(411)
    if condition=='clean':
        return a,b
    if condition=='shuffle':
        y=b.copy()
        for start,count in zip(o,n):
            idx=np.arange(start,start+count)
            y[idx,1:]=b[np.roll(idx,rng.integers(1,count)),1:]
        return a,y
    def params(length):
        t=np.linspace(0,np.pi*2,59)
        def curve():
            return np.sin(t[None,:]+rng.uniform(0,2*np.pi,(length,1)))
        return rng.uniform(-2,2,(length,1))+curve(),1.5*curve()
    shifts=params(len(a))
    if condition=='shared':
        right=[np.repeat(v,n,axis=0) for v in shifts]
    elif condition=='independent':
        right=params(len(b))
    else:
        raise ValueError(condition)
    return warp(a,*shifts),warp(b,*right)

@torch.no_grad()
def rank(work):
    a,b,n,o=load(work,'D3')
    assert len(a)==1045
    with np.load(OUT/'weights.npz') as data:
        weights=dict(data)
    scores={}
    for condition in CONDITIONS:
        x,y=disturb(a,b,n,o,condition)
        v=features(np.repeat(x,n,axis=0),y)
        for tag in MODES:
            z=select(v,tag)
            for seed in SEEDS:
                m=net().eval()
                m.load_state_dict({k:torch.from_numpy(weights[f'{seed}_{tag}_{k}']) for k in m.state_dict()})
                scores[f'{condition}_{tag}_{seed}']=torch.cat([m(t).flatten() for t in z.split(768)]).numpy()
        print(condition,flush=True)
    path=work/'predictions.npz'
    np.savez_compressed(path,**scores)
    (OUT/'predictions.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest()+'\n')

if __name__=='__main__':
    {'fit':fit,'rank':rank}[sys.argv[1]](Path(sys.argv[2]))
