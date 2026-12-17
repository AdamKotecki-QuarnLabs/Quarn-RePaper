"""Diagnostic only: apply previous vertical offsets to the same independently sampled pixels."""
from prepare_s09d import *
from rank_s09d import networks,collect,features,window,torch,CENTERS
from score_s09d import decide,ci,calibrate,folds

def shift(g):
    tr=g['affine']
    cx=(g['start']+g['width']/2-tr[0][2]-tr[0][1]*3356/2)/tr[0][0]
    base=-tr[1][0]*cx+(1-tr[1][1])*3356/2
    return round(tr[1][2]-base)

@torch.no_grad()
def run(work,legacy):
    a,b,n,_,_=collect(work/'anonymous')
    meta=read(work/'key.csv')
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:
        geo={r['doc']:dict(zip(r['order'],r['geometry'])) for r in json.load(f) if r['group']=='D3'}
    docs=np.array([r['doc'] for r in meta]);fold=folds(docs)
    dy=[];ix=[];prior=[];fraction=[]
    for r in meta:
        g=geo[r['doc']]
        left=g[int(r['source'])]
        fraction.append(left['start']%1)
        ids=list(map(int,r['right_ids'].split()))
        dy.extend([shift(left)-shift(g[j]) for j in ids])
        offset=len(prior)
        prior.extend([offset+int(i) for i in r['old_slots'].split()])
        ix.append(ids.index(int(r['old_target'])))
    dy=np.array(dy)
    with np.load(legacy/'D3.npz') as prev:
        change=np.any(window(a,0)!=prev['a'],axis=(1,2))
        diff=np.any(window(b,dy)!=prev['b'][prior],axis=(1,2))
    print('center differs: left, right',change.sum(),diff.sum())
    print('left half px',np.array(fraction)[change].sum())
    scores=[]
    models=networks(OUT.parent/'S09b/weights.npz')
    for c in CENTERS:
        l=np.repeat(window(a,c),n,axis=0);r=window(b,c+dy)
        ok=np.isfinite(l).all((1,2))&np.isfinite(r).all((1,2))
        x=features(l[ok],r[ok])
        s=np.full(len(b),np.nan,'f')
        s[ok]=torch.stack([torch.cat([m(t).flatten() for t in x.split(768)]) for m in models]).mean(0).numpy()
        scores.append(s)
    block=np.split(np.array(scores)[None,:,:],n.cumsum()[:-1],axis=2)
    ctrl=[decide(sub,[0],5,k) for sub,k in zip(block,ix,strict=True)]
    accepted,missed,_=calibrate(ctrl,fold)
    prior5=np.array([int(r['rank']) for r in read(OUT.parent/'S09c/decisions.csv') if r['shift']=='0' and r['mode']=='five'])
    current=np.array([int(r['rank']) for r in read(OUT/'decisions.csv') if r['mode']=='pair5'])
    rank=np.array([r[3] for r in ctrl])
    out=dict(left_changed=int(change.sum()),left_half_changed=int((np.array(fraction)[change]>0).sum()),
            right_changed=int(diff.sum()),first=int(sum(rank==1)),top5=int(sum(rank<=5)),accepted=int(accepted.sum()),
            wrong=int(((rank!=1)&accepted).sum()),hidden=int(missed.sum()),
            pair_vs_control=ci(docs,(current==1).astype(int)-(rank==1)),
            control_vs_previous=ci(docs,(rank==1).astype(int)-(prior5==1)))
    print(out)
    (OUT/'control.json').write_text(json.dumps(out,indent=2)+'\n')
    write(OUT/'control.csv',[dict(doc=r['doc'],pos=r['pos'],y=r['y'],changed=int(change[i]),old_rank=prior5[i],same_pixels=rank[i],pair5=current[i]) for i,r in enumerate(meta)])
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
