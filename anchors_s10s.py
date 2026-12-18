"""Absolute border anchors as a soft reranker over common, cyclic two-page shifts."""
import argparse,json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from retention_s10k import feature_matrix,canonical,margins
from feedback_s10e import read,objective,valid,render
from local_s10f import tile_images
from physical_s10a import load_key
from evaluate_s10c import evaluate
from global_s10h import record

def descriptor(im):
    ink=(np.asarray(im.convert('L'))[4:-4,4:-4]<128)&(np.asarray(im.convert('L'))[4:-4,4:-4]>4)
    h,w=ink.shape
    # Foreground distances to each edge; robust line/column statistics and compact profile.
    out=list(margins(im));out.extend([float(ink.mean()),float(ink.sum()<60)])
    for a in (ink,ink[:,::-1],ink.T,ink[::-1].T):
        z=np.argmax(a,axis=1);nz=a.any(axis=1);v=z[nz]/a.shape[1]
        out.extend([float(nz.mean()),float(np.mean(v)) if len(v) else 0,float(np.std(v)) if len(v) else 0])
        out.extend([float(a[:,:max(1,int(a.shape[1]*q))].mean()) for q in (.04,.10,.20,.35)])
    return np.array(out)
def observe(work):
    p=Path(work);inv=[r for r in read(p/'blind/inventory.csv') if r['group']=='C'];ids=[r['id'] for r in inv];ori={r['id']:int(r['ori']) for r in read(p/'ocr_orientation.csv')}
    tiles=tile_images(inv,ori,p/'blind')
    return ids,inv,ori,tiles,np.stack([descriptor(tiles[i]) for i in range(len(ids))])
def targets(ids,key):
    k={r['id']:r for r in load_key(key)}
    return np.array([[int(k[x]['col'])==1,int(k[x]['col'])==6,int(k[x]['row'])==1,int(k[x]['row'])==6] for x in ids],int)
def fit(train,val,out):
    def group(work,key):
        ids,_,_,_,x=observe(work);return x,targets(ids,key)
    tr=[group(*g) for g in train];va=[group(*g) for g in val];x=np.concatenate([x for x,y in tr]);y=np.concatenate([y for x,y in tr])
    mu=x.mean(0);sd=np.maximum(x.std(0),.005);z=(x-mu)/sd
    co=[];inter=[]
    for j in range(4):
        m=LogisticRegression(C=.25,max_iter=1000,random_state=61393).fit(z,y[:,j]);co.append(m.coef_[0].tolist());inter.append(float(m.intercept_[0]))
    params=dict(mu=mu.tolist(),sd=sd.tolist(),coef=co,intercept=inter,train=[str(g[0]) for g in train],validation=[str(g[0]) for g in val])
    params['validation_auc']=[[float(roc_auc_score(y[:,j],logits(x,params)[:,j])) for j in range(4)] for x,y in va]
    Path(out).write_text(json.dumps(params,indent=2))
def logits(x,p):
    return ((x-np.array(p['mu']))/np.array(p['sd']))@np.array(p['coef']).T+np.array(p['intercept'])
def edge_score(b,F):
    return float(F[b[:,:,0],0].sum()+F[b[:,:,-1],1].sum()+F[b[:,0,:],2].sum()+F[b[:,-1,:],3].sum())
def shifts(b):
    for dy in range(6):
        for dx in range(6):yield dy,dx,canonical(np.roll(b,(dy,dx),axis=(1,2)))
def alignment(b,R):
    return float(R[b[0],b[1]].sum())
def retain(options,name):
    order=sorted(options,key=lambda o:(-o[name],o['parent'],o['dy'],o['dx']));chosen=[]
    # Distinct shifts where possible; preserve different placements rather than duplicate renderings.
    for o in order:
        if all((o['dy'],o['dx'])!=(z['dy'],z['dx']) for z in chosen):chosen.append(o)
        if len(chosen)==3:break
    return chosen
def predict(work,model,parents,out):
    p=Path(work);q=Path(parents);o=Path(out);o.mkdir(parents=True,exist_ok=True)
    ids,inv,ori,tiles,x=observe(p);n=len(ids);ix={i:k for k,i in enumerate(ids)}
    with np.load(q/'evidence.npz',allow_pickle=False) as z:
        assert ids==list(z['ids']);H,V,R=z['H'],z['V'],z['R']
    F=feature_matrix(tiles,n);F=4*(F-.5)
    L=np.vstack([np.clip(logits(x,json.loads(Path(model).read_text())),-3,3),np.zeros(4)])
    base=json.loads((q/'layouts.json').read_text())
    # All six final candidates from A1/A2, plus 36 shared translations each, equal pool across arms.
    base=[l for l in base if l['arm'] in (101,102)]
    pool={}
    originals=[]
    for k,l in enumerate(base):
        b=np.array([[[n if i is None else ix[i] for i in row] for row in page] for page in l['boards']]);valid(b,n)
        originals.append((k,b))
        for dy,dx,z in shifts(b):
            g=objective(z,H,V)+12*alignment(z,R);h=edge_score(z,F);a=edge_score(z,L)
            opt=dict(parent=k,dy=dy,dx=dx,board=z,base=g,heuristic=g+h,learned=g+a,heuristic_edge=h,learned_edge=a)
            pool.setdefault(tuple(z.flat),opt)
    opts=list(pool.values());layouts=[]
    for k,b in originals:
        r=record('C',109,k+1,b,ids,H,V);r.update(parent=k,dy=0,dx=0);layouts.append(r)
    for arm,name in enumerate(('base','heuristic','learned'),110):
        for rank,c in enumerate(retain(opts,name),1):
            b=c['board'];r=record('C',arm,rank,b,ids,H,V);r.update({k:v for k,v in c.items() if k!='board'});layouts.append(r)
            render(b,ids,inv,ori,p/'blind',o/f'arm{arm}_top{rank}')
    (o/'layouts.json').write_text(json.dumps(layouts,indent=2))
    (o/'pool.json').write_text(json.dumps([{**{k:v for k,v in c.items() if k!='board'},'board':c['board'].tolist()} for c in opts],indent=2))
    np.savez_compressed(o/'anchors.npz',ids=ids,heuristic=F,learned=L,features=x)
def score(key,out):
    o=Path(out);m=evaluate(key,o/'layouts.json')['layouts'];ls=json.loads((o/'layouts.json').read_text())
    for r,l in zip(m,ls):r.update(parent=l['parent'],dy=l['dy'],dx=l['dx'])
    with np.load(o/'anchors.npz',allow_pickle=False) as z:
        ids=z['ids'];y=targets(ids,key);a=z['learned'];h=z['heuristic']
    auc={name:[float(roc_auc_score(y[:,j],s[:len(y),j])) for j in range(4)] for name,s in [('heuristic',h),('learned',a)]}
    return dict(auc=auc,layouts=m,pool=len(json.loads((o/'pool.json').read_text())))
if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('fit');p.add_argument('--train',nargs=2,action='append',required=True);p.add_argument('--val',nargs=2,action='append',required=True);p.add_argument('--out',required=True)
    p=sub.add_parser('predict');[p.add_argument(k) for k in ('work','model','parents','out')]
    p=sub.add_parser('score');p.add_argument('key');p.add_argument('out')
    q=vars(a.parse_args());cmd=q.pop('cmd');r=globals()[cmd](**q)
    if cmd=='score':print(json.dumps(r,indent=2))
