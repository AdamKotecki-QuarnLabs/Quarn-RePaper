"""Exploratory post-test complementary lane and equal budget comparison."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from evaluate_s10as import union,rank_id
from evaluate_s10at import rrf
from search_s10am import physical_order

def run(folder,keydir,prior,out):
    verify(keydir,'key.sha256');verify(prior,'retrieval.sha256');verify(out,'votes.sha256')
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    dirs=directions(json.loads((keydir/'key.json').read_text()),heights)
    with np.load(prior/'retrieval.npz') as z:
        ids=list(map(str,z['ids']));roots=z['roots'];c=list(z['modes']).index('color');C=z['V'][c];CD=z['G'][c]/float(z['scale']);tol=float(z['tol'])
    with np.load(out/'votes.npz') as z:
        assert ids==list(map(str,z['ids'])) and np.array_equal(roots,z['roots']);c=list(z['modes']).index('vote');V=z['V'][c];D=z['G'][c]/float(z['scale'])
    ii={x:i for i,x in enumerate(ids)};rr={v:i for i,v in enumerate(roots)}
    rows=[]
    for root,dst,turn,lag in dirs:
        a,t=root.split(':');i=ii[a]*2+int(t);j=ii[dst]*2+turn;q=rr[i]
        co=physical_order(C[q,:,0],i);vo=physical_order(V[q,:,0],i)
        ce=bool(np.any(np.isfinite(C[q,j])&(abs(CD[q,j]-lag)<=tol)));ve=bool(np.any(np.isfinite(V[q,j])&(abs(D[q,j]-lag)<=tol)))
        # union budget means 100/100 or 200/200, dedup and fill via alternating lists.
        # The two-lane score does not choose a final orientation or lag.
        u=union(co,vo);r=rrf(co,vo,len(ids));cr=rank_id(co,j);vr=rank_id(vo,j)
        vals={}
        for name,order,e in [('color',co,ce),('vote',vo,ve),('raw_union',u,ce or ve),('raw_rrf',r,ce or ve)]:
            rank=rank_id(order,j);vals[name]={'rank':rank,'oracle_pool':e}
        rows.append(dict(root=root,dst=dst,values=vals,color_hit200=bool(cr and cr<=200),vote_hit200=bool(vr and vr<=200),color_aligned200=bool(cr and cr<=200 and ce),vote_aligned200=bool(vr and vr<=200 and ve),color_oracle=ce,vote_oracle=ve))
    metrics={}
    for mode in rows[0]['values']:
        a=[r['values'][mode] for r in rows]
        metrics[mode]={str(k):{'id':sum(x['rank'] is not None and x['rank']<=k for x in a),'aligned':sum(x['rank'] is not None and x['rank']<=k and x['oracle_pool'] for x in a)} for k in (50,100,200,400)}
    complement={}
    for metric,a,b in [('id','color_hit200','vote_hit200'),('aligned','color_aligned200','vote_aligned200'),('oracle','color_oracle','vote_oracle')]:
        u=[bool(r[a]) for r in rows];v=[bool(r[b]) for r in rows];complement[metric]={'color':sum(u),'vote':sum(v),'both':sum(x and y for x,y in zip(u,v)),'color_only':sum(x and not y for x,y in zip(u,v)),'vote_only':sum(y and not x for x,y in zip(u,v)),'either':sum(x or y for x,y in zip(u,v))}
    result=dict(exploratory=True,directions=len(rows),metrics=metrics,complement=complement,details=rows)
    (out/'diagnostic.json').write_text(json.dumps(result,indent=2)+'\n');print(metrics,complement)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','keydir','prior','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.prior,a.out)
