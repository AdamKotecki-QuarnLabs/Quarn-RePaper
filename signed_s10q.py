"""Soft duplicate repulsion and frozen-model feature occlusion, no test keys at inference."""
import argparse,json
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from membership_s10p import features,network,labels
from feedback_s10e import read
from local_s10f import tile_images
from partition_s10o import optimize,cut,distance

def duplicate(images):
    # Compare thresholded ink shapes, excluding borders and low-information fragments.
    # Small shifts and 180 degree ambiguity included explicitly; no wrap-around.
    a=np.stack([np.asarray(x.convert('L'))[6:-6,6:-6]<128 for x in images])
    a=a[:,::2,::2].astype(np.float32)
    n=len(a);flat=a.reshape(n,-1);size=flat.sum(1)
    result=np.zeros((n,n));den=size[:,None]+size[None,:]
    for rot in (False,True):
        b=a[:,::-1,::-1] if rot else a
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                shifted=np.zeros_like(b)
                h,w=b.shape[1:]
                shifted[:,max(0,dy):min(h,h+dy),max(0,dx):min(w,w+dx)]=b[:,max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]
                q=2*(flat@shifted.reshape(n,-1).T)/np.maximum(den,1)
                result=np.maximum(result,q)
    result=np.maximum(result,result.T)
    result[(size[:,None]<60)|(size[None,:]<60)]=0
    np.fill_diagonal(result,0)
    return result

def signed_optimize(W,seed=61351,steps=2500):
    # Constant shift preserves every balanced-cut difference, including signed edges.
    B=W.copy();off=max(0.,-float(B.min()));B+=off;np.fill_diagonal(B,0)
    return [(cut(x,W),x) for _,x in optimize(B,seed,steps)]

def predict(work,modelpath,out):
    p=Path(work);ids,f,names,G,L=features(p);n=len(ids)
    m=torch.load(modelpath,weights_only=True);assert m['names']==names
    model=network(len(names));model.load_state_dict(m['state']);model.eval()
    z=(torch.from_numpy(f)-m['mu'])/m['sd']
    styles=[i for i,name in enumerate(names) if name.startswith('style_') or name=='row_correlation']
    texts=[i for i,name in enumerate(names) if name in ('lexical','word_overlap','rare_word_overlap')]
    ranks=[i for i in range(len(names)) if i not in styles+texts]
    scores={'rank':G,'lexical':L}
    for name,keep in [('learned',list(range(len(names)))),('style_only',styles),('text_only',texts),('rank_only',ranks)]:
        x=torch.zeros_like(z);x[:,:,keep]=z[:,:,keep]
        with torch.no_grad():s=torch.sigmoid(model(x).squeeze(-1)).numpy()
        scores[name]=s
    inv=[r for r in read(p/'blind/inventory.csv') if r['group']=='C'];oc={r['id']:r for r in read(p/'ocr_orientation.csv')}
    tiles=tile_images(inv,{i:int(oc[i]['ori']) for i in ids},p/'blind')
    D=duplicate([tiles[i] for i in range(n)])
    # Fixed prior: near-identical fragments may be alternative copies of one position.
    # Soft penalty only: same-page repetitions can contradict this assumption.
    R=np.clip((D-.65)/.35,0,1)
    scores['repulsion_1']=G-R;scores['repulsion_2']=G-2*R
    scores['learned_repulsion']=scores['learned']-R
    for s in scores.values():np.fill_diagonal(s,0)
    parts={};top3={}
    for name,W in scores.items():
        sols=signed_optimize(W)
        parts[name]=sols[0][1].tolist()
        unique=[]
        for cost,x in sols:
            if all(distance(x,np.array(q['labels']))>=4 for q in unique):unique.append(dict(cost=cost,labels=x.tolist()))
            if len(unique)==3:break
        top3[name]=unique
    o=Path(out);o.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(o/'scores.npz',ids=ids,duplicate=D,repulsion=R,**scores)
    (o/'partitions.json').write_text(json.dumps(dict(best=parts,top3=top3),indent=2))
def evaluate(key,pred):
    p=Path(pred);z=np.load(p/'scores.npz',allow_pickle=False);ids=list(z['ids']);y,adj,a=labels(key,ids);ij=np.triu_indices(len(ids),1);tar=y[ij];true=(a==a[0]).astype(int)
    part=json.loads((p/'partitions.json').read_text())
    def acc(x):return len(true)-distance(np.array(x),true)
    result={'methods':{}}
    for name,x in part['best'].items():
        s=z[name][ij];result['methods'][name]=dict(auc=float(roc_auc_score(tar,s)),assignment=int(acc(x)),oracle_top3=int(max(acc(q['labels']) for q in part['top3'][name])),distinct_retained=len(part['top3'][name]))
    from physical_s10a import load_key
    k={r['id']:r for r in load_key(key)}
    samepos=np.array([(k[ids[i]]['row'],k[ids[i]]['col'])==(k[ids[j]]['row'],k[ids[j]]['col']) for i,j in zip(*ij)])
    hit=z['repulsion'][ij]>0
    result['duplicates']=dict(pairs=int(hit.sum()),false_same_page=int((hit&tar).sum()),different_page=int((hit&~tar).sum()),same_position_cross_page=int((hit&~tar&samepos).sum()),cross_page_same_position_total=int((~tar&samepos).sum()),same_page_pairs=int(tar.sum()))
    rng=np.random.default_rng(61352);vals=[acc(rng.permutation(np.r_[np.zeros(len(true)//2,int),np.ones(len(true)//2,int)])) for _ in range(1000)]
    result['random']=dict(mean=float(np.mean(vals)),p95=float(np.quantile(vals,.95)))
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('predict');p.add_argument('work');p.add_argument('modelpath');p.add_argument('out')
    p=sub.add_parser('evaluate');p.add_argument('key');p.add_argument('pred')
    q=vars(a.parse_args());cmd=q.pop('cmd');r=globals()[cmd](**q)
    if cmd=='evaluate':print(json.dumps(r,indent=2))
