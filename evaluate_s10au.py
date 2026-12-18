"""Leave-one-dataset-out development evaluation; no P5. Fixed ridge penalty.
Training chooses a share using actual selected orientation and <=3 lags.
"""
import argparse,csv,json
from pathlib import Path
import numpy as np
from router_s10au import SHARES,BUDGETS,allocate,load_lanes
from evaluate_s10al import directions,verify
from search_s10am import physical_order

def fit(X,Y,alpha=20.):
    mu=X.mean(0);sd=np.maximum(X.std(0),1e-6);Z=np.clip((X-mu)/sd,-5,5)
    ym=Y.mean(0);w=np.linalg.solve(Z.T@Z+alpha*np.eye(Z.shape[1]),Z.T@(Y-ym))
    return mu,sd,ym,w

def predict(model,X):
    mu,sd,ym,w=model
    return np.clip((X-mu)/sd,-5,5)@w+ym

def measure(order,S,D,j,lag,tol):
    for rank,(v,l) in enumerate(order,1):
        if v//2==j//2:
            e=np.isfinite(S[l,v])&(abs(D[l,v]-lag)<=tol)
            return [rank,int(v==j and e.any()),int(v==j and e[0])]
    return [None,0,0]

def load_dataset(folder,keydir,prior,votes,out):
    verify(keydir,'key.sha256');verify(out,'features.sha256')
    ids,roots,S,D,scale,tol=load_lanes(prior,votes)
    with np.load(out/'features.npz') as z:
        assert np.array_equal(ids,z['ids']) and np.array_equal(roots,z['roots']);X=z['X']
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    ii={x:i for i,x in enumerate(ids)};rr={v:i for i,v in enumerate(roots)};rows=[]
    for root,dst,turn,lag in dirs:
        a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;q=rr[i]
        co,vo=[physical_order(S[q,l,:,0],i) for l in (0,1)]
        m=[measure(allocate(co,vo,s,200),S[q],D[q],j,lag,tol) for s in SHARES]
        # Fixed, graded training utility: equal alignment weight at 50/100/200;
        # ID half credit (secondary), no unverified negatives.
        y=[sum((r is not None and r<=k)*(.5+.5*al) for k in (50,100,200))/3 for r,al,st in m]
        rows.append(dict(root=root,dst=dst,q=q,m=m,y=y))
    return X,rows

def train_data(datasets):
    # Average duplicate directions sharing the same root; equal per-dataset weight
    # not necessary here; explicit root sampling.
    X=[];Y=[]
    for x,rows in datasets:
        for q in sorted({r['q'] for r in rows}):
            X.append(x[q]);Y.append(np.mean([r['y'] for r in rows if r['q']==q],0))
    return np.array(X),np.array(Y)

def summarize(rows,choice):
    vals=[r['m'][choice[r['q']]] for r in rows]
    return {str(k):{'id':sum(r is not None and r<=k for r,a,s in vals),
                    'aligned':sum(r is not None and r<=k and a for r,a,s in vals),
                    'strict':sum(r is not None and r<=k and s for r,a,s in vals)} for k in BUDGETS}

def run(base,out):
    datasets={}
    for ds,folder,key in [('p2','al','al'),('p3','am/p3','an'),('p4','aq/p4','ar/key')]:
        datasets[ds]=load_dataset(base/folder,base/key,base/'as'/ds,base/'at'/ds,out/ds)
    result={}
    for ds,(X,rows) in datasets.items():
        tx,ty=train_data([v for d,v in datasets.items() if d!=ds])
        model=fit(tx,ty);pred=predict(model,X);choice=pred.argmax(1);constant=int(ty.mean(0).argmax())
        modes={f'fixed_{s}':summarize(rows,np.full(len(X),i)) for i,s in enumerate(SHARES)}
        modes['train_constant']=summarize(rows,np.full(len(X),constant))
        modes['adaptive']=summarize(rows,choice)
        oracle=np.zeros(len(X),int)
        for q in {r['q'] for r in rows}:oracle[q]=np.mean([r['y'] for r in rows if r['q']==q],0).argmax()
        modes['oracle_exploratory']=summarize(rows,oracle)
        result[ds]=dict(directions=len(rows),roots=len(X),train_roots=len(tx),train_constant=SHARES[constant],choices=np.bincount(choice,minlength=5).tolist(),metrics=modes,rows=rows,chosen_shares=[SHARES[i] for i in choice],features=X.tolist(),model=[v.tolist() for v in model])
        print(ds,len(rows),'choices',result[ds]['choices'],{m:v['200'] for m,v in modes.items()})
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.base,a.out)
