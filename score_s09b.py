from pathlib import Path
import numpy as np
from model_s09b import OUT,SEEDS,MODES,CONDITIONS,load,save,hashlib,sys
from edges_s09a import read

def run(work):
    a,b,n,o=load(work,'D3')
    ref=read(OUT.parent/'S09a/d3_ranks.csv')
    assert all(int(r['choices'])==count for r,count in zip(ref,n,strict=True))
    truth=np.load(work/'D3_truth.npy')
    path=work/'predictions.npz'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==(OUT/'predictions.sha256').read_text().strip()
    with np.load(path) as z:
        predictions=dict(z)
    rows=[dict(doc=r['doc'],pos=r['pos'],y=r['y'],choices=r['choices']) for r in ref]
    measures=[];gains=[];by={}
    docs=np.array([r['doc'] for r in ref])
    groups=[np.flatnonzero(docs==d) for d in np.unique(docs)]
    ix=np.random.default_rng(1712).integers(0,len(groups),(5000,len(groups)))
    sizes=np.array(list(map(len,groups)))
    for cond in CONDITIONS:
        for mode in MODES:
            stack=[]
            for seed in SEEDS:
                k=f'{cond}_{mode}_{seed}'
                s=predictions[k]
                assert np.isfinite(s).all()
                ranks=np.add.reduceat((s>=np.repeat(s[truth],n)).astype('i'),o)
                stack.append(ranks)
                for r,t in zip(rows,ranks):
                    r[k]=t
            v=np.stack(stack)
            by[cond,mode]=(v==1).mean(0)
            measures.append(dict(condition=cond,mode=mode,cases=len(rows),pages=len(groups),
                                **{f'first_{s}':int((w==1).sum()) for s,w in zip(SEEDS,v)},
                                first_pct=round(100*(v==1).mean(),4),top5_pct=round(100*(v<=5).mean(),4)))
    for (cond,mode),v in by.items():
        bases=[('clean',m) for m in ['shape','ink']] if cond=='clean' and mode=='both' else []
        if cond!='clean':
            bases.append(('clean',mode))
        for base in bases:
            diff=v-by[base]
            vals=np.array([diff[g].sum() for g in groups])
            lo,hi=np.percentile(vals[ix].sum(1)*100/sizes[ix].sum(1),[2.5,97.5])
            gains.append(dict(condition=cond,mode=mode,versus=base[1],gain_pp=round(100*diff.mean(),4),
                              low=round(lo,4),high=round(hi,4),pages_better=sum(vals>1.e-6),
                              pages_worse=sum(vals< -1.e-6)))
    save('ranks.csv',rows)
    save('metrics.csv',measures)
    save('gains.csv',gains)

if __name__=='__main__':
    run(Path(sys.argv[1]))
