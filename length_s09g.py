"""Retain separate logits for a post-hoc length control on the same scan."""
from rank_s09g import bank,strips,OUT,write,list5
import sys
import numpy as np
from pathlib import Path
def windows(imgs,lag,weights):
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
            scores.append(vals.reshape(n,-1).numpy())
    return np.array(scores,dtype=np.float32)

def run(folder,weights,work):
    import torch
    data=bank(strips(folder/'test.png'))
    with np.load(OUT/'blind.npz') as z:lag=z['lines_lag'];orig=z['cnn_score']
    scores=windows(data,lag,weights)
    assert scores.shape==(60,60,41)
    np.savez_compressed(work/'windows.npz',logits=scores)
    predictions=[]
    for n in (1,3,7,15,41):
        for start in range(42-n):
            values=torch.from_numpy(scores[:,:,start:start+n].copy()).mean(-1).numpy().astype(float)
            if n==41:
                np.testing.assert_array_equal(values,orig)
                write(work/'repeat.csv',list5(values,lag))
                assert (work/'repeat.csv').read_bytes()==(OUT/'cnn.csv').read_bytes()
            for r in list5(values,lag):
                if r['rank']:predictions.append([n,start,r['src'],r['dst'],'RL'.index(r['side']),r['turn'],r['rank']])
    np.savez_compressed(OUT/'length.npz',pred=np.asarray(predictions,dtype=np.uint8))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
