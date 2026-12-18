"""Measure sparse voting and fixed fusion on partial development keys."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from evaluate_s10as import union,rank_id,KS
from search_s10am import physical_order

def rrf(a,b,n,offset=60):
    q=np.zeros(n,'f');ori=np.full(n,-1,'i4')
    for v in (a,b):
        for i,j in enumerate(v,1):q[j//2]+=1/(offset+i);ori[j//2]=j if ori[j//2]<0 else ori[j//2]
    return [int(ori[j]) for j in np.argsort(-q,kind='stable') if q[j]>0]

def summarize(rows):
    out={}
    for mode in rows[0]['modes']:
        a=[r['modes'][mode] for r in rows]
        out[mode]={'id':{str(k):sum(x['rank'] is not None and x['rank']<=k for x in a) for k in KS},
                   'aligned_pool':{str(k):sum(x['rank'] is not None and x['rank']<=k and x['oracle_pool'] for x in a) for k in KS},
                   'strict':None if a[0]['strict'] is None else {str(k):sum(x['rank'] is not None and x['rank']<=k and x['strict'] for x in a) for k in KS},
                   'oracle_first':None if a[0]['oracle_first'] is None else sum(x['oracle_first'] for x in a),
                   'oracle_pool':sum(x['oracle_pool'] for x in a),
                   'equal50':float(np.mean([x['equal50'] for x in a]))}
    return out

def run(folder,keydir,prior,out):
    verify(keydir,'key.sha256');verify(prior,'retrieval.sha256');verify(out,'votes.sha256')
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    with np.load(prior/'retrieval.npz') as z:ids=list(map(str,z['ids']));roots=z['roots'];V=z['V'];G=z['G'];B=z['B'];S=z['baseS'];D=z['baseD'];scale=float(z['scale']);tol=float(z['tol']);modes=list(map(str,z['modes']))
    with np.load(out/'votes.npz') as z:
        assert ids==list(map(str,z['ids'])) and np.array_equal(roots,z['roots']);assert scale==float(z['scale']) and tol==float(z['tol'])
        VS=z['V'];VG=z['G']/scale;vm=list(map(str,z['modes']));root_counts=z['root_counts'];left_counts=z['left_counts']
    ii={x:i for i,x in enumerate(ids)};rr={v:i for i,v in enumerate(roots)};rng=np.random.default_rng(20261218);details=[]
    for root,dst,turn,lag in dirs:
        a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;q=rr[i]
        possible=np.array([v for v in range(len(ids)) if v not in (i//2,j//2)])
        draws=[set(rng.choice(possible,min(367,len(possible)),replace=False).tolist())|{j//2} for _ in range(30)]
        base=physical_order(B[q],i);raw=physical_order(S[q,:,0],i)
        mode_orders={'baseline':(base,S[q],D[q],False),'baseline_raw':(raw,S[q],D[q],False)}
        for name in ('color','fused'):
            c=modes.index(name);mode_orders[name]=(physical_order(V[c,q,:,0],i),V[c,q],G[c,q]/scale,False)
        for c,name in enumerate(vm):
            mode_orders[name]=(physical_order(VS[c,q,:,0],i),VS[c,q],VG[c,q],False)
        # Fixed fusion with same physical budget. All 6 lag alternatives for either selected ID.
        a,ss,ll,_=mode_orders['color'];b,ts,tl,_=mode_orders['distinct']
        bothS=np.concatenate((ss,ts),1);bothD=np.concatenate((ll,tl),1)
        mode_orders['union_color_vote']=(union(a,b),bothS,bothD,True)
        mode_orders['rrf_color_vote']=(rrf(a,b,len(ids)),bothS,bothD,True)
        row=dict(root=root,dst=dst,turn=turn,lag=lag,root_events=int(root_counts[q]),target_events=int(left_counts[j]),modes={})
        for name,(order,s,d,combined) in mode_orders.items():
            r=rank_id(order,j);e=np.where(np.isfinite(s[j]),abs(d[j]-lag),np.inf)
            chosen=order[r-1] if r else None
            ranked=[v//2 for v in order[:r-1]] if r else []
            ranks=[1+sum(v in dr for v in ranked) if r else len(dr)+1 for dr in draws]
            row['modes'][name]=dict(rank=r,strict=None if combined else bool(chosen==j and e[0]<=tol),oracle_first=None if combined else bool(e[0]<=tol),oracle_pool=bool(np.min(e)<=tol),equal50=float(np.mean(np.array(ranks)<=50)))
        details.append(row)
    result={'directions':len(details),'roots':len(roots),'physical_pool':len(ids),'metrics':summarize(details),'details':details,'root_event_stats':np.percentile(root_counts,[0,25,50,75,100]).tolist(),'left_event_stats':np.percentile(left_counts,[0,25,50,75,100]).tolist()}
    (out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:{'top200':v['id']['200'],'aligned':v['aligned_pool']['200'],'oracle':v['oracle_pool'],'strict12':None if v['strict'] is None else v['strict']['12']} for k,v in result['metrics'].items()})

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','keydir','prior','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.prior,a.out)
