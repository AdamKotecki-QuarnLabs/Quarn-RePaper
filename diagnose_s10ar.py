"""Frozen P4 transfer: separate pool coverage from exact alignment of known pairs."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from paper_s09d import ranking
from search_s10am import physical_order

def run(folder,mat,keydir,out):
    verify(mat,'matrix.sha256');verify(keydir,'key.sha256');verify(out,'predictions.sha256')
    h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    rows=directions(json.loads((keydir/'key.json').read_text()),h)
    with np.load(mat/'matrix.npz') as z:
        ids=list(z['ids']);ix={k:i for i,k in enumerate(ids)};S=z['S'];D=z['D'];rank=ranking(S[:,:,0]);res=[]
        for i,b,v,l in rows:
            u,t=i.split(':');ii=ix[u]*2+int(t);jj=ix[b]*2+v;o=physical_order(rank[ii],ii)
            k=next((k for k,j in enumerate(o,1) if j//2==jj//2),None)
            err=np.where(np.isfinite(S[ii,jj]),abs(D[ii,jj]-l),np.inf)
            res.append(dict(root=i,dst=b,turn=v,rank=k,chosen_turn=(o[k-1]%2 if k else None),reference_lag=l,errors=[float(x) if np.isfinite(x) else None for x in err]))
    counts={str(k):sum(r['rank'] is not None and r['rank']<=k for r in res) for k in (3,12,30,50,100,200,500,2314)}
    oracle={str(k):sum(any(e is not None and e<=7 for e in r['errors'][:k]) for r in res) for k in (1,3,5)}
    pool=sum(r['rank'] is not None and r['rank']<=200 and any(e is not None and e<=7 for e in r['errors']) for r in res)
    outd=dict(physical_identity_by_rank=counts,oracle_alignment=oracle,top200_aligned=pool,unranked=sum(r['rank'] is None for r in res),rows=res)
    (out/'rank_diagnostic.json').write_text(json.dumps(outd,indent=2)+'\n');print({k:v for k,v in outd.items() if k!='rows'})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('folder','mat','keydir','out'):p.add_argument(x,type=Path)
    a=p.parse_args();run(a.folder,a.mat,a.keydir,a.out)
