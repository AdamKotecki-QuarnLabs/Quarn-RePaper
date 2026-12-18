"""Compare coverage and actual selection: no label input before frozen placements."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
KS=(1,3,12,50,100,200)
RERANK=('first','seam','anchored','global')

def selections(P,F,mode):
    finite=np.isfinite(P[...,0]);rank=np.arange(len(P))
    # Prefer high generator-ranked peaks; normalize scores only within physical ID.
    raw=np.where(finite,P[...,2],-np.inf);hi=np.max(raw,axis=1,keepdims=True)
    lo=np.min(np.where(finite,raw,np.inf),axis=1,keepdims=True)
    with np.errstate(invalid='ignore',divide='ignore'):
        prior=np.where(hi-lo>1e-8,(raw-lo)/(hi-lo),1.)
    seam=.50*F[...,0]+.35*F[...,1]+.15*F[...,2]
    score={'first':np.broadcast_to(-np.arange(3),finite.shape),'seam':seam,
           'anchored':.35*prior+.65*seam,'global':.35*prior+.65*seam}[mode]
    score=np.where(finite,score,-np.inf);ix=score.argmax(1)
    if mode=='global':
        # Reciprocal rank preserves retrieval as anchor; modest local-score adjustment.
        g=.60/(1+rank/30)+.40*score[rank,ix]
        rank=np.argsort(-g,kind='stable')
    return rank,ix

def run(folder,keydir,out):
    verify(out,'placements.sha256');verify(keydir,'key.sha256')
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    with np.load(out/'placements.npz') as z:ids=list(z['ids']);roots=z['roots'];P=z['P'];F=z['F'];scale=float(z['scale']);tol=float(z['tol']);modes=list(z['modes'])
    ii={x:i for i,x in enumerate(ids)};rr={v:i for i,v in enumerate(roots)};rows=[]
    for root,dst,turn,lag in dirs:
        a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;q=rr[i];res={}
        for m,p,f in zip(modes,P[:,q],F[:,q]):
            valid=np.isfinite(p[...,0]);v=np.where(valid,p[...,0],-2).astype(int);id_match=(v//2==j//2)&valid
            good=(v==j)&(abs(p[...,3]/scale-lag)<=tol)&valid
            item=dict(id_rank=next((k+1 for k,x in enumerate(id_match.any(1)) if x),None),pool_rank=next((k+1 for k,x in enumerate(good.any(1)) if x),None),selections={})
            for mode in RERANK:
                rank,ix=selections(p,f,mode)
                item['selections'][mode]=next((k+1 for k,z in enumerate(rank) if good[z,ix[z]]),None)
            res[m]=item
        rows.append(dict(root=root,dst=dst,turn=turn,lag=lag,modes=res))
    metrics={}
    for m in modes:
        a=[r['modes'][m] for r in rows]
        metrics[m]={str(k):dict(id=sum(r['id_rank'] is not None and r['id_rank']<=k for r in a),pool=sum(r['pool_rank'] is not None and r['pool_rank']<=k for r in a),**{mode:sum(r['selections'][mode] is not None and r['selections'][mode]<=k for r in a) for mode in RERANK}) for k in KS}
    result=dict(directions=len(rows),roots=len(roots),budget_per_root=600,actual={m:[int(v) for v in np.isfinite(P[z,...,0]).sum((1,2))] for z,m in enumerate(modes)},metrics=metrics,rows=rows)
    (out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n')
    print({m:(r['200'],r['12'],r['3']) for m,r in metrics.items()})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','keydir','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.out)
