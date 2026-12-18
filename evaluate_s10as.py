"""Partial-key development evaluation; unknown pairs never treated as negatives."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from search_s10am import physical_order

KS=(1,3,12,50,100,200,500)
def union(a,b):
    # Alternating order retains pools of both without duplicate physical IDs.
    out=[];seen=set()
    for i in range(max(len(a),len(b))):
        for v in (a,b):
            if i<len(v) and v[i]//2 not in seen:out.append(v[i]);seen.add(v[i]//2)
    return out

def rank_id(order,j):
    return next((i+1 for i,v in enumerate(order) if v//2==j//2),None)

def metrics(details):
    r={}
    for mode in details[0]['modes']:
        a=[d['modes'][mode] for d in details]
        r[mode]={'id':{str(k):sum(x['rank'] is not None and x['rank']<=k for x in a) for k in KS},
                 'aligned_pool':{str(k):sum(x['rank'] is not None and x['rank']<=k and x['oracle_pool'] for x in a) for k in KS},
                 'aligned_top1lag':None if mode=='union' else {str(k):sum(x['rank'] is not None and x['rank']<=k and x['chosen_hit'] for x in a) for k in KS},
                 'oracle1':None if mode=='union' else sum(x['oracle1'] for x in a),'oracle_pool':sum(x['oracle_pool'] for x in a),
                 'equal_pool_mean_top50':float(np.mean([x['equal50'] for x in a])),
                 'equal_pool_mean_top100':float(np.mean([x['equal100'] for x in a]))}
    return r

def run(folder,keydir,out):
    verify(keydir,'key.sha256');verify(out,'retrieval.sha256')
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    with np.load(out/'retrieval.npz') as z:ids=list(map(str,z['ids']));roots=z['roots'];V=z['V'];G=z['G'];B=z['B'];S=z['baseS'];D=z['baseD'];scale=float(z['scale']);tol=float(z['tol']);modes=list(map(str,z['modes']))
    ii={x:i for i,x in enumerate(ids)};rr={v:i for i,v in enumerate(roots)};rng=np.random.default_rng(20261218);details=[]
    for root,dst,turn,lag in dirs:
        a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;q=rr[i]
        # Draw same controlled distractors for all modes, conditioned on target inclusion.
        possible=np.array([v for v in range(len(ids)) if v not in (i//2,j//2)])
        draws=[set(rng.choice(possible,min(367,len(possible)),replace=False).tolist())|{j//2} for _ in range(30)]
        base=physical_order(B[q],i);raw=physical_order(S[q,:,0],i)
        mode_orders={'baseline':(base,S[q],D[q]),'baseline_raw':(raw,S[q],D[q])}
        for c,name in enumerate(modes):
            order=physical_order(V[c,q,:,0],i);mode_orders[name]=(order,V[c,q],G[c,q]/scale)
        # Union adds lag variants from the old and new scorers for either selected physical ID.
        order=union(base,mode_orders['fused'][0]);ls=np.concatenate((D[q],G[modes.index('fused'),q]/scale),axis=1);ss=np.concatenate((S[q],V[modes.index('fused'),q]),axis=1)
        mode_orders['union']=(order,ss,ls)
        row=dict(root=root,dst=dst,turn=turn,lag=lag,modes={})
        for name,(order,s,d) in mode_orders.items():
            r=rank_id(order,j);e=np.where(np.isfinite(s[j]),abs(d[j]-lag),np.inf)
            chosen=order[r-1] if r else None
            # Union has five old and three new hypotheses; others three maxima, except baseline uses all five.
            choose_hit=None if name=='union' else bool(chosen==j and e[0]<=tol)
            ranked=[v//2 for v in order[:r-1]] if r else []
            ranks=[1+sum(v in dr for v in ranked) if r else len(dr)+1 for dr in draws]
            row['modes'][name]=dict(rank=r,chosen_hit=choose_hit,oracle1=None if name=='union' else bool(e[0]<=tol),oracle_pool=bool(np.min(e)<=tol),equal50=float(np.mean(np.array(ranks)<=50)),equal100=float(np.mean(np.array(ranks)<=100)))
        details.append(row)
    result={'directions':len(details),'roots':len(roots),'physical_pool':len(ids),'metrics':metrics(details),'details':details}
    (out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:{'top200':v['id']['200'],'aligned':v['aligned_pool']['200'],'oracle':v['oracle_pool'],'equal50':round(v['equal_pool_mean_top50'],3)} for k,v in result['metrics'].items()})

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','keydir','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.out)
