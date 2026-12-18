"""Exploratory count-matched control: trim challenger to baseline actual count."""
import argparse,json
from pathlib import Path
import numpy as np
from evaluate_s10al import verify

def run(base):
    out={}
    for p in ('p2','p3','p4'):
        folder=base/p;verify(folder,'placements.sha256')
        d=json.loads((folder/'evaluation.json').read_text())
        with np.load(folder/'placements.npz') as z:
            P=z['P'];roots=z['roots'];ids=list(z['ids']);scale=float(z['scale']);tol=float(z['tol']);modes=list(z['modes'])
        rr={int(i):q for q,i in enumerate(roots)};ii={v:i for i,v in enumerate(ids)}
        mode={}
        for b,c in [(0,1),(3,4),(6,7)]:
            wins=loss=hit=0
            for r in d['rows']:
                a,t=r['root'].split(':');q=rr[ii[a]*2+int(t)];j=ii[r['dst']]*2+r['turn']
                arr=P[c,q].reshape(-1,4);valid=arr[np.isfinite(arr[:,0])]
                limit=int(np.isfinite(P[b,q,...,0]).sum());v=valid[:limit]
                ok=bool(np.any((v[:,0]==j)&(abs(v[:,3]/scale-r['lag'])<=tol)))
                old=r['modes'][modes[b]]['pool_rank'] is not None
                hit+=ok;wins+=ok and not old;loss+=old and not ok
            mode[modes[c]]=dict(exact_baseline_count_pool=hit,wins=wins,losses=loss)
        out[p]=mode
    (base/'budget_control.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);run(p.parse_args().base)
