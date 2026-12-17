"""Aggregate all diagnostic window lengths on fixed pairs."""
import numpy as np
from eval_extra_s09g import locked,OUT,read,write
from collections import defaultdict
def assess():
    locked('length_pre');locked('len_frozen')
    with np.load(OUT/'length.npz') as z:arr=z['pred'].astype(int)
    targets={(int(r['src']),int(r['dst']),'RL'.index(r['side']),int(r['turn'])) for r in read(OUT/'pairs.csv')
             if r['mode']=='cnn' and r['scope']=='blind30' and abs(float(r['error']))<=3}
    assert len(targets)==36
    metrics=[];all_windows=[]
    for n in (1,3,7,15,41):
        hits=[]
        for start in range(42-n):
            sub=arr[(arr[:,0]==n)&(arr[:,1]==start)]
            assert len(sub)==150
            count=sum(tuple(row[2:6]) in targets for row in sub)
            hits.append(count)
            all_windows.append(dict(length=n,start=start,hits=count))
        metrics.append(dict(length=n,span=28*(n-1)+26,starts=len(hits),low=min(hits),mean=round(float(np.mean(hits)),3),
                            median=float(np.median(hits)),high=max(hits)))
    write(OUT/'length_summary.csv',metrics);write(OUT/'starts.csv',all_windows)
if __name__=='__main__':assess()
