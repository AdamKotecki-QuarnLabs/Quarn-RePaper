"""Small pair CNN. Training uses synthetic geometry only. Rank files precede scoring."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
import torch
from torch import nn
from edges_s09a import OUT,save

torch.set_num_threads(3)
torch.use_deterministic_algorithms(True)
EPOCHS=12
SEED=1712

def net():
    return nn.Sequential(nn.Conv1d(5,16,5,padding=2),nn.SiLU(),
                         nn.Conv1d(16,16,5,padding=2),nn.SiLU(),
                         nn.Conv1d(16,8,3,padding=1),nn.SiLU(),
                         nn.AdaptiveAvgPool1d(1),nn.Flatten(),nn.Linear(8,1))

def inputs(a,b):
    # Both profiles are recorded as downward. Reverse and negate the second.
    x=a[:,4:55].copy()
    x-=x.mean(1,keepdims=True)
    y=-b[:,::-1]
    best=np.full(len(x),1e8)
    match=np.zeros_like(x)
    for k in range(-4,5):
        z=y[:,4+k:55+k]
        z=z-z.mean(1,keepdims=True)
        s=np.sqrt(np.mean((x-z)**2,axis=1))+.1*abs(k)
        take=s<best
        match[take]=z[take]
        best[take]=s[take]
    diff=x-match
    grad=np.diff(diff,axis=1,prepend=diff[:,:1])
    return best,np.stack((x/6,match/6,diff/3,abs(diff)/3,abs(grad)),1).astype('f')

def perturb(a,rng):
    # Independent registration errors. Never change which edges are positives.
    n,w=a.shape
    x=np.arange(w)[None,:]
    enabled=rng.random((n,1))<.75
    j=np.clip(x+rng.integers(-3,4,(n,1)),0,w-1)
    warp=gaussian_filter1d(rng.normal(size=a.shape),2,axis=1)*2.5
    noise=warp+rng.normal(0,.35,a.shape)+rng.normal(0,.04,(n,1))*(x-w//2)
    return np.where(enabled,np.take_along_axis(a,j,axis=1)+noise,a).astype('f')

def train(work,augmented):
    torch.manual_seed(SEED)
    rng=np.random.default_rng(SEED)
    noise=np.random.default_rng(42)
    model=net()
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    bank=[]
    for seed in range(201,213):
        p=np.load(work/f'input_{seed}.npy')
        edges=np.load(work/f'key_{seed}.npy')
        edges=np.concatenate([edges,edges[:,::-1]])
        assert len(np.unique(edges[:,0]))==len(edges)
        bank.append((p,edges))
    log=[]
    for epoch in range(EPOCHS):
        samples=[]
        for p,edges in bank:
            i,j=edges.T
            neg=rng.integers(0,len(p),len(i))
            bad=(neg//2==i//2)|(neg==j)
            while bad.any():
                neg[bad]=rng.integers(0,len(p),bad.sum())
                bad=(neg//2==i//2)|(neg==j)
            a=p[np.r_[i,i]]
            b=p[np.r_[j,neg]]
            if augmented:
                a=perturb(a,noise)
                b=perturb(b,noise)
            samples.append((inputs(a,b)[1],np.r_[np.ones(len(i)),np.zeros(len(i))]))
        x=torch.from_numpy(np.concatenate([s[0] for s in samples]))
        y=torch.from_numpy(np.concatenate([s[1] for s in samples])).float()
        tot=0.
        for ix in torch.randperm(len(x)).split(256):
            loss=nn.functional.binary_cross_entropy_with_logits(model(x[ix]).flatten(),y[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot+=float(loss.detach())*len(ix)
        log.append(dict(augmented=int(augmented),epoch=epoch+1,examples=len(x),
                        bce=round(tot/len(x),6)))
    return model.eval(),log

def fit(work):
    log=[]
    for name in ['plain','jitter']:
        m,steps=train(work,name=='jitter')
        print(name,steps[-1],sum(p.numel() for p in m.parameters()),flush=True)
        log.extend(steps)
        np.savez_compressed(OUT/(name+'.npz'),**{k:v.detach().numpy() for k,v in m.state_dict().items()})
    save('learning.csv',log)

def models():
    ms=[]
    for name in ['plain','jitter']:
        m=net()
        with np.load(OUT/(name+'.npz'),allow_pickle=False) as z:
            m.load_state_dict({k:torch.from_numpy(z[k]) for k in z.files})
        ms.append(m.eval())
    return ms

@torch.no_grad()
def rank(work):
    ms=models()
    hashes={}
    for seed in [301,302,303,304,305,'real']:
        p=np.load(work/f'input_{seed}.npy')
        assert p.shape==(378,59)
        scores=np.zeros((3,len(p),len(p)),dtype='f')
        a,b=np.indices(scores.shape[1:]).reshape(2,-1)
        for start in range(0,len(a),1024):
            i,j=a[start:start+1024],b[start:start+1024]
            val,x=inputs(p[i],p[j])
            scores[0,i,j]=val
            for n,m in enumerate(ms,1):
                scores[n,i,j]=-m(torch.from_numpy(x)).flatten().numpy()
        scores=(scores+scores.transpose(0,2,1))/2
        scores[:,np.arange(len(p))[:,None]//2==np.arange(len(p))[None,:]//2]=np.inf
        file=work/f'scores_{seed}.npy'
        np.save(file,scores)
        hashes[str(seed)]=hashlib.sha256(file.read_bytes()).hexdigest()
    (OUT/'scores.sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')

if __name__=='__main__':
    {'fit':fit,'rank':rank}[sys.argv[1]](Path(sys.argv[2]))
