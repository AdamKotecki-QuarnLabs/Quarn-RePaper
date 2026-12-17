"""Score frozen binary ink suggestions. Never use an aligned scan as model input."""
import sys,json
from pathlib import Path
import numpy as np
from gaps_s08l import OUT,digest,readrows,ROOT
from match_s08i import save

MODES=('blank','linear','direct','diffusion')

def counts(pred,gt):
    return np.array([(pred&gt).sum(),(pred&~gt).sum(),(~pred&gt).sum(),(~pred&~gt).sum()])

def f1(a):
    t,p,n,_=a.T
    return 2*t/np.maximum(1,2*t+p+n)

def report(a):
    tp,fp,fn,tn=map(int,a)
    return dict(pixels=int(sum(a)),tp=tp,fp=fp,fn=fn,tn=tn,
                precision=round(tp/(tp+fp),6) if tp+fp else '',
                recall=round(tp/(tp+fn),6) if tp+fn else '',f1=round(float(f1(a)),6))

def verify_lock(folder):
    lock=json.loads((OUT/'lock.json').read_text())
    if lock['weights']!=digest(OUT/'weights.npz'):
        raise ValueError('Different weights')
    for kind in ['inputs','outputs']:
        if len(lock[kind])!=20:
            raise ValueError('Incomplete test set')
        for f,sha in lock[kind].items():
            if digest(folder/f)!=sha:
                raise ValueError('Changed '+f)

def run(folder):
    folder=Path(folder)
    verify_lock(folder)
    pages=[];coverage=[];stats={};cases=[]
    good={(r['doc'],int(r['position'])) for r in readrows(ROOT/'S08i/strips.csv')
          if r['group']=='D2' and r['next_image']=='consistent' and r['next_index_ok']=='1'}
    for f in sorted(folder.glob('D2_D???.npz')):
        doc=f.stem.split('_')[1]
        z=np.load(f);r=np.load(f.with_suffix('.ref.npz'));a=np.load(f.with_suffix('.pred.npz'))
        ok=r['ok'];T=z['T'];C=z['C'];Y=r['Y']<160
        if np.any(T&~z['M']) or np.any(z['X'][T]!=226):
            raise ValueError('Would overwrite observed data')
        P={m:a[m]>=.5 if m!='blank' else np.zeros_like(T) for m in MODES}
        if any(np.any(p&~T) for p in P.values()):
            raise ValueError('Unmasked predictions')
        wc=T.sum(-1,keepdims=True)
        allowed=T&ok[:,None,None]
        strong=ok&(r['S'][:,3:].min(1)>=.70)&np.array([(doc,int(pos)) in good for pos,_,_ in C])
        masks={'all':allowed,'1-2':allowed&(wc<=2),'3-4':allowed&(wc>=3)&(wc<=4),
               '5-8':allowed&(wc>=5),'strict':T&strong[:,None,None]}
        coverage.append(dict(doc=doc,windows=len(ok),aligned=int(ok.sum()),candidate=int(T.sum()),
                             evaluated=int(allowed.sum()),strong=int(strong.sum()),
                             generated=int(P['diffusion'].sum()),unmasked_edits=0))
        for key,m in masks.items():
            for mode,p in P.items():
                vals=counts(p[m],Y[m])
                stats.setdefault((key,mode),[]).append(vals)
                if key=='all':
                    pages.append(dict(doc=doc,method=mode,**report(vals)))
        for j in np.flatnonzero(ok):
            pos,x,y=map(int,C[j])
            cases.append(dict(doc=doc,window=int(j),seam=pos,x=x,y=y,strong=int(strong[j]),
                              ink=int(Y[j][T[j]].sum()),pixels=int(T[j].sum()),
                              **{m:int(((p[j]!=Y[j])&T[j]).sum()) for m,p in P.items()}))
    summary=[dict(subset=k,method=m,**report(np.sum(v,axis=0))) for (k,m),v in stats.items()]
    rng=np.random.default_rng(20261217)
    idx=rng.integers(20,size=(10000,20))
    differences=[]
    d=np.array(stats['all','diffusion'])
    for method in ('linear','direct'):
        b=np.array(stats['all',method])
        delta=f1(d[idx].sum(1))-f1(b[idx].sum(1))
        lo,hi=np.quantile(delta,[.025,.975])
        differences.append(dict(against=method,delta=round(float(f1(d.sum(0))-f1(b.sum(0))),6),
                                low=round(float(lo),6),high=round(float(hi),6),wins=int((f1(d)>f1(b)).sum())))
    for name,rows in [('coverage',coverage),('pages',pages),('summary',summary),('bootstrap',differences)]:
        save(OUT/(name+'.csv'),rows)
    save(folder/'cases.csv',cases)
    print({k:sum(r[k] for r in coverage) for k in list(coverage[0])[1:]})

if __name__=='__main__':
    run(sys.argv[1])
