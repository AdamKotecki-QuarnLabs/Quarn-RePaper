"""Printed strip experiment. No original page or estimated positions are read here."""
from pathlib import Path
import numpy as np
import sys
from scipy import fft
from scipy.ndimage import gaussian_filter1d as smooth
from strip_s09f import strips,desc
from paper_s09d import ranking
from context_s09e import rows,write

OUT=Path(__file__).parent/'docs/S09g'
SHIFT=np.arange(-180,181)

def bank(seq):
    return [v for im in seq for v in (im,im[::-1,::-1])]

def line_profile(v):
    # Clip after pooling to reduce the influence of a single wide, dark letter.
    p=np.sqrt(np.clip(v[:,7:-7].mean(1),0,.45))
    p[:80]=0;p[-80:]=0
    return np.pad(smooth(p,1.8)-smooth(p,9),(0,1800-len(p)))

def field(imgs,kind):
    if kind=='line':
        r=l=np.stack([line_profile(v)[None,:] for v in imgs])
    elif kind=='border':
        def tip(v):
            z=smooth(v[:,2:5].mean(1),.85)
            z[:50]=0;z[-50:]=0
            return np.pad(z,(0,1800-len(z)))[None,:]
        l,r=[np.stack([tip(v[:,::step]) for v in imgs]) for step in (1,-1)]
    else:
        l,r=[np.stack([desc(v[:,::step]) for v in imgs]) for step in (1,-1)]
    a,b=[fft.rfft(v,n=3600) for v in (l,r)]
    out=[]
    for i in range(len(imgs)):
        xy=fft.irfft(b[i]*a.conj(),n=3600)[:,:,SHIFT]
        val=2*xy/(8+((r[i]**2).sum(1)+(l**2).sum(2))[:,:,None])
        v=val[:,0]+.22*val[:,1] if kind=='edge' else val[:,0]
        out.append(v)
    return np.stack(out)

def take(volume,lag):
    return np.take_along_axis(volume,(lag+180)[:,:,None],axis=-1)[:,:,0].astype(float)

def neural(imgs,lag,weights):
    import torch
    from model_s09b import net
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with np.load(weights) as w:
        models=[]
        for seed in (1712,1713,1714):
            m=net()
            m.load_state_dict({k:torch.from_numpy(w[f'{seed}_ink_{k}']) for k in m.state_dict()})
            models.append(m.eval())
    # Input masks have about two columns of padding. Physical sampling is
    # approximately half that of D2. Interpolate only inside the scoring routine.
    def profiles(v):
        return np.pad(np.stack([v[:,a:b].mean(1) for a,b in [(3,5),(5,7),(7,10)]]),((0,0),(0,1800-len(v))))
    l,r=[np.stack([profiles(v[:,::step]) for v in imgs]) for step in (1,-1)]
    n=len(imgs)
    # Symmetric windows cover the same central section irrespective of the queries.
    samples=np.arange(310,1440,28)[:,None]+np.arange(-25,26)[None,:]*.5
    def interp(arr,k,index):
        assert index.min()>=0 and index.max()<1799
        low=np.floor(index).astype(int);t=(index-low).astype('f')
        return (arr[k[:,None,None],:,low]*(1-t[...,None])+arr[k[:,None,None],:,low+1]*t[...,None]).transpose(0,1,3,2)
    scores=[]
    with torch.inference_mode():
        for i in range(n):
            pos=samples[None,:,:]+lag[i,:,None,None]/2
            left=interp(r,np.full(n,i),pos)
            right=interp(l,np.arange(n),pos-lag[i,:,None,None])
            x=np.concatenate([np.zeros((n,len(samples),5,51),'f'),left,right,abs(left-right),left*right],axis=2)
            X=torch.from_numpy(np.ascontiguousarray(x.reshape(-1,17,51)))
            vals=torch.stack([torch.cat([m(t).flatten() for t in X.split(768)]) for m in models]).mean(0)
            scores.append(vals.reshape(n,-1).mean(1).numpy())
    return np.array(scores,dtype=float)

def list5(score,lag):
    return rows(ranking(score),lag,np.full_like(score,-np.inf))

def run(folder,work,weights):
    data=strips(folder/'test.png')
    assert len(data)==30
    imgs=bank(data)
    edge=field(imgs,'edge');line=field(imgs,'line');border=field(imgs,'border')
    de=SHIFT[edge.argmax(2)]
    dl=SHIFT[line.argmax(2)]
    scores={'baseline':(take(edge,de),de),'lines':(take(edge,dl),dl),
            'border':(take(border,dl),dl),'cnn':(neural(imgs,dl,weights),dl)}
    for mode,(s,d) in scores.items():
        write(OUT/(mode+'.csv'),list5(s,d))
    np.savez_compressed(work/'evidence.npz',edge=edge,line=line,border=border)
    np.savez_compressed(OUT/'blind.npz',**{k+'_'+m:v for k,t in scores.items() for m,v in zip(('score','lag'),t)})
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
