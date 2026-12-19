"""Private evaluator: run only after immutable prediction hashes have been recorded."""
import argparse,hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np
def rank_metrics(cost,positive,ks=(1,3,5,10,20)):
    cost=np.asarray(cost).copy();np.fill_diagonal(cost,np.inf);n=len(cost)
    rows=[]
    for a,b in positive:
        value=cost[a,b];assert np.isfinite(value) and a!=b
        better=int((cost[a]<value-1e-12).sum());ties=int((abs(cost[a]-value)<=1e-12).sum())
        assert ties>0
        rows.append((a,[max(0,min(k-better,ties))/ties for k in ks],sum(1/p for p in range(better+1,better+ties+1))/ties))
    hits=np.array([r[1] for r in rows]);mrr=np.array([r[2] for r in rows])
    grouped=defaultdict(list)
    for i,r in enumerate(rows):grouped[r[0]].append(i)
    return dict(n=len(rows),queries=len(grouped),pool=n-1,expected_hits={f'top{k}':float(hits[:,i].sum()) for i,k in enumerate(ks)},macro_query_recall={f'top{k}':float(np.mean([hits[ix,i].mean() for ix in grouped.values()])) for i,k in enumerate(ks)},mrr=float(mrr.mean()),chance={f'top{k}':k/(n-1) for k in ks})
def edges(g,axis):
    a,b=(g[:,:-1],g[:,1:]) if axis=='right' else (g[:-1],g[1:])
    return list(zip(map(int,a.flat),map(int,b.flat)))
def layout_score(g,key,H,V):
    assert sorted(g.flat)==sorted(key.flat)
    true={ax:set(edges(key,ax)) for ax in ('right','down')}
    es={ax:set(edges(g,ax)) for ax in true}
    return dict(correct_positions=int((g==key).sum()),right=int(len(es['right']&true['right'])),down=int(len(es['down']&true['down'])),total=int(sum(len(es[ax]&true[ax]) for ax in true)),objective=float(H[g[:,:-1],g[:,1:]].sum()+V[g[:-1,:],g[1:,:]].sum()))
def evaluate(kind,pred,key):
    z=np.load(pred,allow_pickle=False);k=json.loads(key.read_text())
    if kind=='pairing':
        pairs=k['pairs'];positive=[(a,b) for a,b in pairs]+[(b,a) for a,b in pairs]
        return {name:rank_metrics(z[name],positive) for name in z.files}
    if kind=='dunhuang':
        positive=[(a,b) for g in k['groups'] for a in g for b in g if a!=b]
        return {name:rank_metrics(z[name],positive) for name in z.files}
    g=np.array(k['grid']);H=z['right'];V=z['down']
    result={ax:rank_metrics(z[ax],edges(g,ax)) for ax in ('right','down')}
    for stage in ('initial','refined'):
        a=z[stage]
        result[stage]=[layout_score(q,g,H,V) for q in a]
        result[stage+'_union']=sum(len(set.union(*(set(edges(q,ax)) for q in a))&set(edges(g,ax))) for ax in ('right','down'))
    result['reference_objective']=layout_score(g,g,H,V)['objective']
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('kind','pred','key','out'):p.add_argument(name)
    a=p.parse_args();pred=Path(a.pred);key=Path(a.key)
    result=evaluate(a.kind,pred,key)
    Path(a.out).write_text(json.dumps(dict(pred_sha256=hashlib.sha256(pred.read_bytes()).hexdigest(),result=result),indent=2)+'\n')
