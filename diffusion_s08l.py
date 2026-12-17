"""Small conditional diffusion on existing between-strip gaps, with an MLP control."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import torch
from torch import nn
from torch.nn.functional import binary_cross_entropy_with_logits as bce
from gaps_s08l import OUT,digest

SEED=20261217
STEPS=12
DRAWS=8
TRAIN_STEPS=2400
FEATURES=7*20*2+8
torch.set_num_threads(2)

def features(X,M,T):
    if (T&~M).any() or np.any(X[T]!=226):
        raise ValueError('Unsafe mask')
    i,y=np.where(T.any(-1))
    row=T[i,y]
    l=row.argmax(1);w=row.sum(1)
    if np.any(w>8) or np.any(l<7) or np.any(l+w>25):
        raise ValueError('Bad span')
    active=np.arange(8)[None,:]<w[:,None]
    x=l[:,None]+np.arange(8)[None,:]
    if not np.all(T[i[:,None],y[:,None],x][active]):
        raise ValueError('Non-contiguous span')
    # Centre horizontally on the gap. Show the MLP the surviving scan and mask.
    rr=(y[:,None,None]+np.arange(-3,4)[None,:,None]).clip(0,31)
    cc=(l[:,None,None]+w[:,None,None]//2+np.arange(-10,10)[None,None,:]).clip(0,31)
    m=M[i[:,None,None],rr,cc]
    u=X[i[:,None,None],rr,cc].astype('f')
    ctx=np.clip((220-u)/160,0,1)*(~m)
    cond=np.concatenate([ctx.reshape(len(i),140),m.reshape(len(i),140),active],1).astype('f')
    # Piecewise linear grayscale interpolation, then threshold at 160.
    a=X[i,y,l-1].astype(float);b=X[i,y,l+w].astype(float)
    gray=a[:,None]+(b-a)[:,None]*(1+np.arange(8))/(w[:,None]+1)
    return cond,active,(i,y,x),gray

def training_set(folder):
    chunks=[]
    for f in sorted(Path(folder).glob('D3_D???.npz')):
        z=np.load(f);r=np.load(f.with_suffix('.ref.npz'))
        ok=r['ok']
        cond,active,(i,y,x),_=features(z['X'][ok],z['M'][ok],z['T'][ok])
        truth=r['Y'][ok][i[:,None],y[:,None],x]<160
        chunks.append((cond,active,truth))
    if len(chunks)!=100:
        raise ValueError('Missing training pages')
    return [torch.from_numpy(np.concatenate(a)).float() for a in zip(*chunks)]

def model():
    return nn.Sequential(nn.Linear(FEATURES+10,160),nn.SiLU(),nn.Linear(160,128),
                         nn.SiLU(),nn.Linear(128,96),nn.SiLU(),nn.Linear(96,8))

def inputs(c,xt,t):
    theta=t*(torch.pi/2)
    return torch.cat([c,xt,theta.cos(),theta.sin()],1)

def train(folder):
    torch.manual_seed(SEED)
    c,active,y=training_set(folder)
    print('training',c.shape,active.sum().item(),(active*y).sum().item(),flush=True)
    stats=[]
    states={}
    for mode in ('direct','diffusion'):
        torch.manual_seed(SEED)
        net=model()
        opt=torch.optim.AdamW(net.parameters(),lr=.002)
        scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,TRAIN_STEPS,eta_min=.0002)
        rng=torch.Generator().manual_seed(SEED+1)
        for k in range(TRAIN_STEPS):
            j=torch.randint(len(y),(512,),generator=rng)
            clean=(2*y[j]-1)
            t=torch.rand(len(j),1)
            t[::5]=1
            noise=torch.randn_like(clean)
            noisy=((t*torch.pi/2).cos()*clean+(t*torch.pi/2).sin()*noise)*active[j]
            if mode=='direct':
                noisy.zero_();t.zero_()
            logits=net(inputs(c[j],noisy,t))
            loss=(bce(logits,y[j],reduction='none')*active[j]).sum()/active[j].sum()
            opt.zero_grad();loss.backward();opt.step();scheduler.step()
            if k%600==599:
                print(mode,k+1,float(loss.detach()),flush=True)
                stats.append([mode,k+1,round(float(loss.detach()),6)])
        for name,value in net.state_dict().items():
            states[mode+'_'+name]=value.numpy()
    np.savez_compressed(OUT/'weights.npz',**states)
    info=dict(seed=SEED,rows=len(y),pixels=int(active.sum()),dark=int((active*y).sum()),
              parameters=sum(p.numel() for p in net.parameters()),loss=stats,torch=str(torch.__version__))
    (OUT/'training.json').write_text(json.dumps(info,indent=2)+'\n')

def load_model(mode):
    net=model()
    with np.load(OUT/'weights.npz',allow_pickle=False) as z:
        net.load_state_dict({k:torch.from_numpy(z[mode+'_'+k]) for k in net.state_dict()})
    return net.eval()

@torch.no_grad()
def sample(net,c,mask):
    # Deterministic DDIM steps per random start. The model estimates P(ink | x_t, c, t).
    z=torch.randn_like(mask)*mask
    for j in range(STEPS,0,-1):
        t=torch.full((len(c),1),j/STEPS)
        q=net(inputs(c,z,t)).sigmoid()
        a=np.pi*j/(2*STEPS);b=np.pi*(j-1)/(2*STEPS)
        clean=(2*q-1)*mask
        eps=(z-np.cos(a)*clean)/np.sin(a)
        z=(np.cos(b)*clean+np.sin(b)*eps)*mask
    return q

def scatter(T,idx,active,v):
    i,y,x=idx
    out=np.zeros_like(T,dtype='f')
    out[i[:,None],y[:,None],x]=v*active
    return out

@torch.no_grad()
def predict(folder):
    torch.manual_seed(SEED+2)
    direct=load_model('direct');diff=load_model('diffusion')
    lock={'weights':digest(OUT/'weights.npz'),'inputs':{},'outputs':{}}
    files=sorted(Path(folder).glob('D2_D???.npz'))
    if len(files)!=20:
        raise ValueError('Missing test pages')
    for f in files:
        p=np.load(f);T=p['T']
        cond,active,idx,gray=features(p['X'],p['M'],T)
        c=torch.from_numpy(cond);mask=torch.from_numpy(active).float()
        reg=direct(inputs(c,mask*0,mask[:,:1]*0)).sigmoid()
        draws=torch.stack([sample(diff,c,mask) for _ in range(DRAWS)])
        arrays={name:scatter(T,idx,active,values) for name,values in
                [('linear',gray<160),('direct',reg.numpy()),('diffusion',draws.mean(0).numpy()),
                 ('spread',draws.std(0).numpy())]}
        out=f.with_suffix('.pred.npz')
        np.savez_compressed(out,**arrays)
        lock['inputs'][f.name]=digest(f);lock['outputs'][out.name]=digest(out)
    (OUT/'lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
    print('lock',digest(OUT/'lock.json'),flush=True)

if __name__=='__main__':
    {'train':train,'predict':predict}[sys.argv[1]](sys.argv[2])
