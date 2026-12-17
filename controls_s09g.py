"""Controls on frozen line estimates, with no reference data."""
from rank_s09g import bank,strips,OUT,neural,list5,write
from pathlib import Path
import numpy as np
import sys
CONTROLS=('old_cnn','plus','minus','shuffle')
def run(folder,weights):
    imgs=bank(strips(folder/'test.png'))
    rng=np.random.default_rng(116802)
    order=rng.permutation(len(imgs)//2)
    src=np.empty_like(order);src[order]=np.roll(order,1)
    assert np.all(src!=np.arange(len(order)))
    with np.load(OUT/'blind.npz') as z:
        old=z['baseline_lag'];line=z['lines_lag']
    for mode in CONTROLS:
        lag=old if mode=='old_cnn' else line
        data=[v.copy() for v in imgs]
        # Only the left edge of an oriented candidate is used as the second input.
        # The right edge of each query remains unmodified.
        for j,v in enumerate(imgs):
            if mode in ('plus','minus'):
                data[j][:,:11]=np.roll(v[:,:11],32 if mode=='plus' else -32,axis=0)
            elif mode=='shuffle':
                b=imgs[2*src[j//2]+j%2]
                n=min(len(v),len(b))
                data[j][:,:11]=0
                data[j][:n,:11]=b[:n,:11]
        result=neural(data,lag,weights)
        write(OUT/(mode+'.csv'),list5(result,lag))
        print(mode,flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
