"""Group-held-out learned same-page affinity, no labels in feature extraction or inference."""
import argparse,json,re,hashlib
from pathlib import Path
import numpy as np
import torch
from torch import nn
from sklearn.metrics import roc_auc_score,balanced_accuracy_score,brier_score_loss
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from feedback_s10e import read
from local_s10f import tile_images
from diversity_s10l import lexical_matrix,line_profiles
from partition_s10o import optimize
from physical_s10a import load_key

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-8)
def diffmat(a):
    return np.abs(a[:,None]-a[None,:])
def features(work):
    p=Path(work);inv=[r for r in read(p/'blind/inventory.csv') if r['group']=='C'];ids=[r['id'] for r in inv];n=len(ids);ix={i:k for k,i in enumerate(ids)}
    oc={r['id']:r for r in read(p/'ocr_orientation.csv')};ori={i:int(oc[i]['ori']) for i in ids}
    pp=[r for r in read(p/'predictions.csv') if r['group']=='C']
    R=np.full((4,n,n),13.,dtype=float);A=np.zeros((n,n));directions=['RIGHT','LEFT','DOWN','UP']
    for r in pp:
        i,j=ix[r['from_id']],ix[r['to_id']];R[directions.index(r['direction']),i,j]=int(r['rank'])
        if r['accepted']=='1':A[i,j]=A[j,i]=1
    F=[];names=[]
    def add(name,a):
        assert a.shape==(n,n) and np.isfinite(a).all();assert np.allclose(a,a.T);F.append(a);names.append(name)
    reciprocal=np.stack([2/(R[d]+R[d^1].T)*(np.maximum(R[d],R[d^1].T)<=12) for d in range(4)])
    W=reciprocal.max(axis=0);W=np.maximum(W,W.T);np.fill_diagonal(W,0)
    top3=np.max(reciprocal*(np.maximum(R,R[[1,0,3,2]].transpose(0,2,1))<=3),axis=0);top3=np.maximum(top3,top3.T)
    for name,d in [('horizontal',[0,1]),('vertical',[2,3])]:
        v=reciprocal[d].max(axis=0);add(name,np.maximum(v,v.T))
    add('max_affinity',W);add('reciprocal_top3',top3);add('accepted',A)
    for name,M in [('rank',W),('top3',top3),('accepted',A)]:
        u=unit(M);add(name+'_common_neighbors',u@u.T);q=M@M;add(name+'_two_hop',q/(np.max(q)+1e-8))
    # Coarse style cues: compare line spacing/periodicity, not absolute tile or page identities.
    tiles=tile_images(inv,ori,p/'blind');profile=line_profiles(tiles,n)[:n]
    desc=[]
    for i in range(n):
        q=profile[i];qs=gaussian_filter1d(q,1);z=qs-qs.mean();ac=np.correlate(z,z,'full')[len(z)-1:];ac/=max(ac[0],1e-8)
        peaks=find_peaks(qs,distance=12,prominence=.015)[0];gaps=np.diff(peaks)
        lo=12;hi=min(85,len(ac));period=lo+int(np.argmax(ac[lo:hi]))
        ar=np.array(tiles[i].convert('L'));ink=(ar<128)&(ar>4)
        # Character height proxy: runs of foreground rows; robust median.
        runs=np.diff(np.r_[False,ink[:,4:-4].sum(1)>3,False].astype(int));starts=np.flatnonzero(runs==1);ends=np.flatnonzero(runs==-1)
        lengths=ends-starts;lengths=lengths[lengths>=2]
        desc.append([period,float(ac[period]),float(np.median(gaps)) if len(gaps) else 0,float(np.std(gaps)) if len(gaps)>1 else 0,float(np.median(lengths)) if len(lengths) else 0,float(ink.mean()),float(qs.std()),float(len(peaks))])
    desc=np.array(desc)
    for k,name in enumerate(['period','period_strength','line_gap','gap_std','ink_run','ink_fraction','row_std','line_count']):add('style_'+name,diffmat(desc[:,k]))
    add('row_correlation',unit(profile)@unit(profile).T)
    L=lexical_matrix(oc,ids);add('lexical',L)
    # Generic set overlap, no token identity passed to classifier.
    tokens=[set(re.findall(r'[^\W\d_]{4,}',oc[i]['text'+str(ori[i])].lower())) for i in ids]
    df={w:sum(w in a for a in tokens) for w in set().union(*tokens)}
    common=np.zeros((n,n));rare=common.copy()
    for i in range(n):
        for j in range(i+1):
            t=tokens[i]&tokens[j];union=tokens[i]|tokens[j]
            common[i,j]=common[j,i]=len(t)/max(1,len(union))
            rare[i,j]=rare[j,i]=sum(np.log((n+1)/(1+df[w])) for w in t)/max(1,len(union))
    add('word_overlap',common);add('rare_word_overlap',rare)
    return ids,np.stack(F,axis=-1).astype('float32'),names,top3,L

def labels(key,ids):
    k={r['id']:r for r in load_key(key) if r['present']=='1' and r['group']=='C'}
    a=np.array([k[i]['sheet'] for i in ids]);rows=np.array([int(k[i]['row']) for i in ids]);cols=np.array([int(k[i]['col']) for i in ids])
    y=(a[:,None]==a[None,:]);adj=y&((abs(rows[:,None]-rows[None,:])+abs(cols[:,None]-cols[None,:]))==1)
    return y,adj,a

def network(n):
    return nn.Sequential(nn.Linear(n,32),nn.ReLU(),nn.Dropout(.10),nn.Linear(32,16),nn.ReLU(),nn.Linear(16,1))
def pairs(f):
    i,j=np.triu_indices(len(f),1);return f[i,j],(i,j)

def load_groups(specs):
    groups=[]
    for work,key in specs:
        ids,f,names,_,_=features(work);xx,ij=pairs(f);y,adj,_=labels(key,ids)
        groups.append((xx,y[ij].astype('float32'),Path(work).name))
    return groups,names

def fit(train,val,out):
    torch.manual_seed(61330);torch.set_num_threads(2);np.random.seed(61330)
    tr,names=load_groups(train);va,n2=load_groups(val);assert names==n2
    X=np.concatenate([x for x,y,g in tr]);Y=np.concatenate([y for x,y,g in tr])
    mu=X.mean(0);sd=np.maximum(X.std(0),1e-5);X=torch.from_numpy((X-mu)/sd);Y=torch.from_numpy(Y)
    model=network(len(names));opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.01);loss=nn.BCEWithLogitsLoss()
    best=-1;best_epoch=0;state=None;history=[]
    for epoch in range(1,31):
        model.train()
        for ii in torch.randperm(len(Y)).split(256):
            opt.zero_grad();l=loss(model(X[ii]).flatten(),Y[ii]);l.backward();opt.step()
        model.eval()
        with torch.no_grad():scores=[roc_auc_score(y,model(torch.from_numpy((x-mu)/sd)).flatten().numpy()) for x,y,g in va]
        av=float(np.mean(scores));history.append(dict(epoch=epoch,validation_auc=av))
        if av>best:
            best=av;best_epoch=epoch;state={k:v.detach().clone() for k,v in model.state_dict().items()}
    p=Path(out);p.mkdir(exist_ok=True,parents=True)
    torch.save(dict(state=state,mu=torch.from_numpy(mu),sd=torch.from_numpy(sd),names=names),p/'membership.pt')
    (p/'training.json').write_text(json.dumps(dict(train=[dict(group=g,pairs=len(y),positive=int(y.sum())) for _,y,g in tr],validation=[dict(group=g,pairs=len(y)) for _,y,g in va],features=names,best_epoch=best_epoch,validation_auc=best,history=history),indent=2))
    return p/'membership.pt'

def predict(work,modelpath,out):
    ids,f,names,G,L=features(work);n=len(ids);m=torch.load(modelpath,weights_only=True);assert m['names']==names
    model=network(len(names));model.load_state_dict(m['state']);model.eval()
    with torch.no_grad():score=torch.sigmoid(model((torch.from_numpy(f)-m['mu'])/m['sd']).squeeze(-1)).numpy()
    np.fill_diagonal(score,0);np.fill_diagonal(G,0);np.fill_diagonal(L,0)
    # Fixed graph rules and equal partition search. No test labels used here.
    W={'rank':G,'lexical':L,'learned':score,'hybrid':.5*score+.5*G}
    partitions={}
    for k,a in W.items():partitions[k]=optimize(a,61331,2500)[0][1].tolist()
    rng=np.random.default_rng(61332);partitions['random']=rng.permutation(np.r_[np.zeros(n//2,int),np.ones(n//2,int)]).tolist()
    p=Path(out);p.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(p/'predictions.npz',ids=np.array(ids),rank=G,lexical=L,learned=score,hybrid=W['hybrid'],features=f)
    (p/'partitions.json').write_text(json.dumps(partitions,indent=2))

def evaluate(work,key,pred):
    p=Path(pred);z=np.load(p/'predictions.npz',allow_pickle=False);ids=list(z['ids']);y,adj,a=labels(key,ids);ij=np.triu_indices(len(ids),1);target=y[ij];tadj=adj[ij];scores={}
    for name in ['rank','lexical','learned','hybrid']:
        s=z[name][ij];nonadj=~tadj
        scores[name]=dict(auc=float(roc_auc_score(target,s)),nonadj_same_page_auc=float(roc_auc_score(target[nonadj],s[nonadj])),adjacent_auc=float(roc_auc_score(tadj,s)))
        if name=='learned':scores[name].update(balanced_accuracy=float(balanced_accuracy_score(target,s>=.5)),brier=float(brier_score_loss(target,s)))
    partitions=json.loads((p/'partitions.json').read_text());true=(a==a[0]).astype(int)
    scores['assignment']={k:int(max(np.sum(np.array(x)==true),np.sum(np.array(x)!=true))) for k,x in partitions.items()}
    scores['top3_rank_pair_same_page_rate']=float(target[z['rank'][ij]>0].mean()) if (z['rank'][ij]>0).any() else None
    scores['top3_rank_pair_adjacent_rate']=float(tadj[z['rank'][ij]>0].mean()) if (z['rank'][ij]>0).any() else None
    scores['same_page_pairs']=int(target.sum());scores['adjacent_pairs']=int(tadj.sum());scores['pairs']=len(target)
    return scores

if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    t=sub.add_parser('fit');t.add_argument('--train',nargs=2,action='append',required=True);t.add_argument('--val',nargs=2,action='append',required=True);t.add_argument('--out',required=True)
    t=sub.add_parser('predict');t.add_argument('work');t.add_argument('modelpath');t.add_argument('out')
    t=sub.add_parser('evaluate');t.add_argument('work');t.add_argument('key');t.add_argument('pred')
    q=vars(a.parse_args());cmd=q.pop('cmd');r=globals()[cmd](**q)
    if cmd=='evaluate':print(json.dumps(r,indent=2))
