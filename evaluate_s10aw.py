"""Compare identical AB pools, contextual rankings vs pair baseline and shuffled controls."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
KS=(1,3,12)
WEIGHTS=(0.,.15,.30,.50)
def select(hyp,w,bonus=None):
    if bonus is None:bonus=[h['context']['value'] if h['context'] else 0. for h in hyp]
    scores=[(1-w)*h['base']+w*b for h,b in zip(hyp,bonus)]
    out=[];seen=set()
    for i in np.argsort(-np.array(scores),kind='stable'):
        h=hyp[i]
        if h['j']//2 not in seen:out.append(h);seen.add(h['j']//2)
    return out
def hit(h,j,lag,scale,tol):
    return h['j']==j and abs(h['lag']/scale-lag)<=tol
def run(folder,keydir,out):
    verify(out,'layouts.sha256');verify(keydir,'key.sha256')
    z=json.loads((out/'layouts.json').read_text());ids=z['ids'];scale=z['scale'];tol=z['tol']
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights);ii={v:i for i,v in enumerate(ids)}
    rng=np.random.default_rng(20261218);result={}
    for mode,rootrows in z['modes'].items():
        rr={r['root']:r['hyp'] for r in rootrows};rows=[];null=np.zeros((30,len(KS)),int)
        # Permute independently per root, not per direction; same pool and distribution.
        shuffle={i:[rng.permutation([h['context']['value'] if h['context'] else 0. for h in hyp]) for _ in range(30)] for i,hyp in rr.items()}
        for root,dst,turn,lag in dirs:
            a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;hyp=rr[i]
            row=dict(root=root,dst=dst,lag=lag,turn=turn,pool=any(hit(h,j,lag,scale,tol) for h in hyp),supported_pool=any(hit(h,j,lag,scale,tol) and h['context'] for h in hyp),ranks={})
            for w in WEIGHTS:
                s=select(hyp,w);row['ranks'][str(w)]=next((k+1 for k,h in enumerate(s) if hit(h,j,lag,scale,tol)),None)
            for n,bonus in enumerate(shuffle[i]):
                s=select(hyp,.30,bonus)
                for k,K in enumerate(KS):null[n,k]+=any(hit(h,j,lag,scale,tol) for h in s[:K])
            rows.append(row)
        metrics={str(w):{str(k):sum(r['ranks'][str(w)] is not None and r['ranks'][str(w)]<=k for r in rows) for k in KS} for w in WEIGHTS}
        result[mode]=dict(directions=len(rows),pool=sum(r['pool'] for r in rows),supported_pool=sum(r['supported_pool'] for r in rows),metrics=metrics,null_mean=null.mean(0).tolist(),null_min=null.min(0).tolist(),null_max=null.max(0).tolist(),rows=rows)
    (out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n');print({m:{k:v for k,v in r.items() if k!='rows'} for m,r in result.items()})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','keydir','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.out)
