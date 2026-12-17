"""Cross-fit refusal on other pages, then apply identical thresholds to the controls."""
import csv,hashlib,sys
from pathlib import Path
import numpy as np
from profiles_s09c import OUT,read,SHIFTS
MODES=('one','five','five_search')
DELTA=(0,-3,3)

def write(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def folds(doc):
    order=np.random.default_rng(1713).permutation(np.unique(doc))
    by={d:i%5 for i,d in enumerate(order)}
    return np.array([by[d] for d in doc])

def combine(arr,mode,delta):
    ii=[SHIFTS.index(delta+s) for s in ((-3,0,3) if mode=='five_search' else (0,))]
    valid=np.isfinite(arr).all((1,2))
    if mode=='one':
        valid[1:]=False
    if not valid[0]:
        assert delta==0 and np.isfinite(arr[0,2]).all()
        return arr[0,2],1
    return arr[valid][:,ii,:].mean(0,dtype='d').max(0),int(valid.sum())

def confidence(values):
    order=np.argsort(-values,kind='stable')
    first,second=order[:2]
    return int(first),min(values[first],values[first]-values[second])

def threshold(score,right,missing):
    # Evaluate all tied scores together. Never accept a tie between candidates.
    i=np.argsort(-score)
    s=score[i]
    n=np.arange(1,len(i)+1)
    errors=np.searchsorted(np.sort(missing),s,side='left')
    ok=(s>0)&np.r_[s[1:]!=s[:-1],True]&(right[i].cumsum()*100>=95*n)&((len(i)-errors)*100<=len(i))
    return float(s[ok][-1]) if ok.any() else np.inf

def decisions(S,n,truth,mode,delta):
    rows=[]
    for block,key in zip(np.split(S,n.cumsum()[:-1],axis=2),truth,strict=True):
        v,k=combine(block,mode,delta)
        best,score=confidence(v)
        _,absent=confidence(np.delete(v,key))
        rows.append((best,score,absent,k,((v>=v[key]).sum())))
    return np.array(rows).T

def ci(docs,v):
    _,idx=np.unique(docs,return_inverse=True)
    total=np.bincount(idx,weights=v)
    size=np.bincount(idx)
    samples=np.random.default_rng(1713).integers(len(size),size=(5000,len(size)))
    q=100*total[samples].sum(1)/size[samples].sum(1)
    return dict(diff_pp=round(100*v.mean(),4),low=round(np.percentile(q,2.5),4),
                high=round(np.percentile(q,97.5),4),better=int((total>0).sum()),worse=int((total<0).sum()))

def run(work,old):
    p=work/'scores.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(OUT/'scores.sha256').read_text().strip()
    with np.load(p) as z:
        S,n=z['scores'],z['counts']
    truth=np.load(old/'D3_truth.npy')-np.r_[0,n.cumsum()[:-1]]
    assert ((truth>=0)&(truth<n)).all()
    meta=read(OUT.parent/'S09a/d3_ranks.csv')
    docs=np.array([r['doc'] for r in meta])
    f=folds(docs)
    log=[];metrics=[];cuts=[];change=[]
    baseline={}
    def pct(x,y):
        return round(100*x/y,4) if y else ''
    for mode in MODES:
        for dy in DELTA:
            pred,score,absent,count,rank=decisions(S,n,truth,mode,dy)
            right=rank==1
            if dy==0:
                cut=np.empty(len(truth))
                for k in range(5):
                    train=f!=k
                    t=threshold(score[train],right[train],absent[train])
                    cut[~train]=t
                    cuts.append(dict(mode=mode,fold=k,threshold=t,calibration=int(train.sum()),
                                     accepted=int((score[train]>=t).sum()),wrong=int(((score[train]>=t)&~right[train]).sum()),
                                     false_absent=int((absent[train]>=t).sum()),held_out=int((~train).sum())))
            accept=score>=cut
            false=absent>=cut
            total=len(truth)
            good=int((accept&right).sum())
            m=int(accept.sum())
            metrics.append(dict(mode=mode,shift=dy,cases=total,first=int(right.sum()),first_pct=pct(right.sum(),total),
                    top5=int((rank<=5).sum()),accepted=m,good=good,wrong=m-good,refused=total-m,
                    coverage_pct=pct(m,total),precision_pct=pct(good,m),false_absent=int(false.sum()),
                    false_absent_pct=pct(false.sum(),total),full_windows=int((count==(1 if mode=='one' else 5)).sum())))
            baseline[mode,dy]=right.astype(int)
            if mode!='one':
                other='one' if mode=='five' else 'five'
                change.append(dict(mode=mode,versus=other,shift=dy,**ci(docs,baseline[mode,dy]-baseline[other,dy])))
            for i,r in enumerate(meta):
                log.append(dict(doc=r['doc'],pos=r['pos'],y=r['y'],choices=n[i],fold=f[i],mode=mode,shift=dy,
                    windows=int(count[i]),pred=int(pred[i]),key=int(truth[i]),rank=int(rank[i]),confidence=score[i],
                    no_mate_confidence=absent[i],accepted=int(accept[i]),false_absent=int(false[i])))
    write(OUT/'decisions.csv',log)
    write(OUT/'metrics.csv',metrics)
    write(OUT/'thresholds.csv',cuts)
    write(OUT/'changes.csv',change)
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
