"""Matched task: 59 pixels of an oriented long edge at 300 dpi."""
from physical_s09a import collect,inputs,net,EPOCHS,SEED,nn,torch,gaussian_filter1d
from edges_s09a import OUT,read,save,partition
from freeze_s08i import verify
import numpy as np
from pathlib import Path
import sys

def simulated():
    items=[]
    for seed in range(501,513):
        lab=partition((3300,2520),'d2',300,seed,angle=.6)
        for y in range(182,3180,305):
            block=lab[y-29:y+30]
            order=block[29]
            ids=order[np.r_[True,np.diff(order)!=0]]
            left=[];right=[];ind=[]
            for j,k in enumerate(ids):
                m=block==k
                if m.sum(1).min()<30:
                    continue
                l=m.argmax(1)
                r=2519-m[:,::-1].argmax(1)
                if np.any((r-l+1)!=m.sum(1)):
                    continue
                left.append(-l[::-1])
                right.append(r)
                ind.append(j)
            def norm(q):
                v=gaussian_filter1d(np.array(q,dtype=float),1,axis=-1)
                return (v-v.mean(axis=-1,keepdims=True)).astype('f')
            a,b=norm(right),norm(left)
            for i in range(len(ind)-1):
                if ind[i+1]!=ind[i]+1 or np.any(right[i]+1!=-left[i+1][::-1]):
                    continue
                items.append((str(seed),i,y,a[i],np.delete(b,i,axis=0),i))
    return items

def phase(model,rows,n,seed):
    torch.manual_seed(seed)
    rng=np.random.default_rng(seed)
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    for epoch in range(EPOCHS):
        selected=rows if n==len(rows) else [rows[k] for k in rng.choice(len(rows),n,replace=False)]
        a=np.stack([r[3] for r in selected])
        b=np.stack([r[4][r[5]] for r in selected])
        neg=np.stack([v[(j+rng.integers(1,len(v)))%len(v)] for _,_,_,_,v,j in selected])
        x=torch.from_numpy(inputs(np.vstack((a,b,a,neg)),np.vstack((b,a,neg,a)))[1])
        y=torch.cat((torch.ones(2*n),torch.zeros(2*n)))
        for ix in torch.randperm(len(x)).split(256):
            loss=nn.functional.binary_cross_entropy_with_logits(model(x[ix]).flatten(),y[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()

@torch.no_grad()
def ranks(model,rows):
    a=np.vstack([np.repeat(a[None,:],len(b),0) for d,p,y,a,b,j in rows])
    b=np.vstack([r[4] for r in rows])
    def pred(a,b):
        x=torch.from_numpy(inputs(a,b)[1])
        return torch.cat([model(t).flatten() for t in x.split(1024)]).numpy()
    score=pred(a,b)+pred(b,a)
    start=0
    out=[]
    for d,p,y,a,b,j in rows:
        s=score[start:start+len(b)]
        out.append(int((s>=s[j]).sum()))
        start+=len(b)
    return out

def run(archive,folder):
    verify(archive)
    train=collect(archive,folder,'D2')
    test=collect(archive,folder,'D3')
    ref=read(OUT/'d3_ranks.csv')
    assert [(d,p,y) for d,p,y,*_ in test]==[(r['doc'],int(r['pos']),int(r['y'])) for r in ref]
    sim=simulated()
    print('windows',len(train),len(test),len(sim),flush=True)
    records=[];trace=[]
    for seed in range(SEED,SEED+3):
        scores={}
        for prefix,prior in [('real',train),('virtual',sim)]:
            torch.manual_seed(seed)
            m=net()
            phase(m,prior,len(train),seed+200)
            if prefix=='virtual':
                scores['virtual_only']=ranks(m,test)
            phase(m,train,len(train),seed+400)
            scores[prefix+'_then_real']=ranks(m,test)
        torch.manual_seed(seed)
        m=net()
        phase(m,train,len(train),seed+400)
        scores['real_only']=ranks(m,test)
        for key,v in scores.items():
            n=v.count(1)
            records.append(dict(seed=seed,regime=key,sim_pool=len(sim),queries=len(test),
                                first=n,top5=sum(k<=5 for k in v)))
        for i,(doc,pos,y,*_) in enumerate(test):
            trace.append(dict(seed=seed,doc=doc,pos=pos,y=y,**{k:v[i] for k,v in scores.items()}))
        print(records[-4:],flush=True)
    save('warmup.csv',records)
    save('warmup_ranks.csv',trace)
    # Compare against both controls using the same final D2 schedule.
    groups=sorted(set(r['doc'] for r in trace))
    ix=np.random.default_rng(SEED).integers(0,len(groups),(5000,len(groups)))
    out=[]
    for method in ['real_only','real_then_real']:
        grp=[[int(r['virtual_then_real']==1)-int(r[method]==1) for r in trace if r['doc']==g] for g in groups]
        sums=np.array(list(map(sum,grp)))
        sizes=np.array(list(map(len,grp)))
        lo,hi=np.percentile(sums[ix].sum(1)*100/sizes[ix].sum(1),[2.5,97.5])
        out.append(dict(reference=method,gain_pp=round(100*sums.sum()/sizes.sum(),3),lo=round(lo,3),hi=round(hi,3)))
    save('warmup_gain.csv',out)
if __name__=='__main__':
    run(*sys.argv[1:])
