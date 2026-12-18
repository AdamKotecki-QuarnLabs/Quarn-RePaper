"""Post-test diagnostic: rank of known pairs, no tuning or changed predictions."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from paper_s09d import ranking
from search_s10am import physical_order

def run(folder,out):
 for m in ('matrix.sha256','key.sha256','predictions.sha256'):verify(out,m)
 h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};rows=directions(json.loads((out/'key.json').read_text()),h)
 with np.load(out/'matrix.npz') as z:
  ids=list(z['ids']);S=z['S'][:,:,0];D=z['D'][:,:,0];rank=ranking(S);res=[]
  for i,b,v,l in rows:
   u,t=i.split(':');ii=ids.index(u)*2+int(t);jj=ids.index(b)*2+v;o=physical_order(rank[ii],ii);k=next((k for k,j in enumerate(o,1) if j//2==jj//2),None);res.append(dict(root=i,dst=b,turn=v,rank=k,chosen_turn=(o[k-1]%2 if k else None),best_lag=int(D[ii,jj]),reference_lag=l))
  counts={str(k):sum(r['rank'] is not None and r['rank']<=k for r in res) for k in (3,12,30,50,100,200,500,1104)};outd=dict(physical_identity_by_rank=counts,median_rank=float(np.median([r['rank'] for r in res if r['rank'] is not None])),max_rank=max(r['rank'] for r in res if r['rank'] is not None),unranked=sum(r['rank'] is None for r in res),rows=res);(out/'rank_diagnostic.json').write_text(json.dumps(outd,indent=2)+'\n');print({k:v for k,v in outd.items() if k!='rows'})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.folder,a.out)
