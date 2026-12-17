"""Diagnostic on observed side profiles only. Coordinates come from the frozen S08i layout."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
import sys,io,gzip,zipfile,csv,json
from seat_s08l2 import boundary
from freeze_s08i import index,maskfile,verify
from edges_s09a import OUT,read,save
from cnn_s09a import net,inputs,models,EPOCHS,SEED,nn,torch

def sample(job):
    archive,folder,row,keys,candidates=job
    group,d=row['group'],row['doc']
    h=int(np.load(Path(folder)/(group+'_'+d+'.npz'))['shape'][0])
    with zipfile.ZipFile(archive) as z:
        sides=[boundary(np.load(io.BytesIO(z.read(maskfile(keys[i-1]))),allow_pickle=False)>0,geo,h)
               for i,geo in zip(row['order'],row['geometry'])]
    result=[]
    for pos,ys in sorted(candidates.items()):
        last=-100
        seq=sorted(ys,key=lambda n:(abs(n-h/2),n)) if group=='D3' else sorted(ys)
        for y in seq:
            if y-29<0 or y+30>h or y-last<59:
                continue
            sl=slice(y-29,y+30)
            ok=[i for i,(_,_,v) in enumerate(sides) if i!=pos and v[sl].all()]
            if len(ok)<10 or pos+1 not in ok or not sides[pos][2][sl].all():
                continue
            ids=np.random.default_rng([SEED,int(d[1:]),pos,y]).permutation(ok)
            a=sides[pos][1][sl]
            b=np.stack([-sides[i][0][sl][::-1] for i in ids])
            def norm(x):
                p=gaussian_filter1d(x.astype(float),1,axis=-1)
                return (p-p.mean(axis=-1,keepdims=True)).astype('f')
            result.append((d,pos+1,y,norm(a),norm(b),ids.tolist().index(pos+1)))
            last=y
            if group=='D3':
                break
    return result

def collect(archive,folder,g):
    good={(r['doc'],int(r['position'])-1) for r in read(OUT.parent/'S08i/strips.csv')
          if r['group']==g and r['next_image']=='consistent' and r['next_index_ok']=='1'}
    cand={}
    with gzip.open(OUT.parent/f'S08l1/{g}_audit.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            d,i=r['doc'],int(r['seam'])-1
            if (d,i) in good and r['left_ok']==r['right_ok']=='True' and abs(int(r['left_y'])-int(r['right_y']))<=2:
                cand.setdefault(d,{}).setdefault(i,[]).append(int(r['y'])+16)
    with zipfile.ZipFile(archive) as z:
        lookup={d:k for d,k,_ in index(z,g)}
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:
        geo=json.load(f)
    jobs=[(archive,folder,r,lookup[r['doc']],cand[r['doc']]) for r in geo if r['group']==g and
          r['doc'] in cand and (g!='D2' or r['doc']!='D002')]
    with ProcessPoolExecutor(4) as pool:
        return [r for batch in pool.map(sample,jobs) for r in batch]

def fit(rows):
    save('d2_windows.csv',[dict(doc=d,pos=p,y=y,choices=len(b)) for d,p,y,a,b,j in rows])
    print('D2',len(rows),len(set(r[0] for r in rows)),flush=True)
    torch.manual_seed(SEED)
    rng=np.random.default_rng(SEED)
    model=net()
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    a=np.stack([r[3] for r in rows])
    b=np.stack([r[4][r[5]] for r in rows])
    for epoch in range(EPOCHS):
        neg=np.stack([v[(j+rng.integers(1,len(v)))%len(v)] for _,_,_,_,v,j in rows])
        x=torch.from_numpy(inputs(np.vstack((a,b,a,neg)),np.vstack((b,a,neg,a)))[1])
        y=torch.cat((torch.ones(2*len(rows)),torch.zeros(2*len(rows))))
        for ix in torch.randperm(len(x)).split(256):
            loss=nn.functional.binary_cross_entropy_with_logits(model(x[ix]).flatten(),y[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
    np.savez_compressed(OUT/'d2.npz',**{k:v.detach().numpy() for k,v in model.state_dict().items()})

@torch.no_grad()
def evaluate(rows):
    ms=models()
    m=net()
    with np.load(OUT/'d2.npz') as z:
        m.load_state_dict({k:torch.from_numpy(z[k]) for k in z.files})
    ms.append(m.eval())
    a=np.vstack([np.repeat(a[None,:],len(b),0) for d,p,y,a,b,j in rows])
    b=np.vstack([r[4] for r in rows])
    def score(p,q):
        s,t=inputs(p,q)
        chunks=torch.from_numpy(t).split(1024)
        return np.stack([s]+[-torch.cat([m(t).flatten() for t in chunks]).numpy() for m in ms])
    scores=.5*(score(a,b)+score(b,a))
    result=[];start=0
    names=['shape','plain','jitter','d2']
    for d,pos,y,a,b,j in rows:
        s=scores[:,start:start+len(b)]
        start+=len(b)
        rank=(s<=s[:,j,None]).sum(1)
        result.append(dict(doc=d,pos=pos,y=y,choices=len(b),**dict(zip(names,rank))))
    save('d3_ranks.csv',result)
    docs=sorted(set(r['doc'] for r in result))
    print('D3',len(rows),len(docs),np.mean([1/r['choices'] for r in result]))
    groups=[np.array([i for i,r in enumerate(result) if r['doc']==doc]) for doc in docs]
    ix=np.random.default_rng(SEED).integers(0,len(docs),(5000,len(docs)))
    n=np.array(list(map(len,groups)))[ix].sum(1)
    summary=[]
    for name in names:
        ranks=np.array([r[name] for r in result])
        gain=(ranks==1).astype(int)-np.array([r['shape']==1 for r in result])
        by=np.array([gain[g].sum() for g in groups])
        lo,hi=np.percentile(by[ix].sum(1)*100/n,[2.5,97.5])
        summary.append(dict(method=name,pages=len(docs),total=len(ranks),first=(ranks==1).sum(),top5=(ranks<=5).sum(),
                            median=np.median(ranks),gain_pp=round(gain.mean()*100,3),lo=round(lo,3),hi=round(hi,3),
                            wins=(gain>0).sum(),losses=(gain<0).sum()))
    save('d3_summary.csv',summary)

if __name__=='__main__':
    mode,archive,folder=sys.argv[1:]
    verify(archive)
    if mode=='fit':
        fit(collect(archive,folder,'D2'))
    elif mode=='evaluate':
        evaluate(collect(archive,folder,'D3'))
    else:
        raise ValueError(mode)
