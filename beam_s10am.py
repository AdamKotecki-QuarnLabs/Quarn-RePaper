"""Three competing local lateral layouts, no reference key in generation."""
import argparse,json,hashlib,time
from pathlib import Path
import numpy as np
from paper_s09d import ranking
from search_s10am import physical_order
from evaluate_s10al import verify

def options(S,D,ranks,i,width):
 out=[]
 for j in physical_order(ranks[i],i)[:width]:
  # only comparable total-score peaks; opposite orientation evaluated too
  for t in (j,j^1):
   if not np.isfinite(ranks[i,t]):continue
   for p in range(3):
    if np.isfinite(S[i,t,p]):out.append((t,int(D[i,t,p]),float(ranks[i,t]+S[i,t,p]-S[i,t,0])))
 return sorted(out,key=lambda v:(-v[2],v[0],v[1]))

def beam(root,opts,depth=4,k=3):
 states=[((root,),(),0.)];visits=0
 for _ in range(depth-1):
  cand=[]
  for ids,lags,s in states:
   seen={j//2 for j in ids}
   for j,l,v in opts[ids[-1]]:
    visits+=1
    if j//2 not in seen:cand.append((ids+(j,),lags+(l,),s+v))
  if not cand:break
  # Protect diversity of first physical neighbor; deterministic tie order.
  cand.sort(key=lambda v:(-v[2],v[0],v[1]));seen=set();states=[]
  for p in cand:
   first=p[0][1]//2
   if first in seen:continue
   seen.add(first);states.append(p)
   if len(states)==k:break
 return states,visits

def generate(out):
 verify(out,'matrix.sha256');t=time.monotonic();z=np.load(out/'matrix.npz');S,D,ids=z['S'],z['D'],list(z['ids']);rank=ranking(S[:,:,0]);pred={};cost={}
 for width in (12,50):
  opts=[options(S,D,rank,i,width) for i in range(len(rank))];visits=0;rows={}
  for i in range(len(rank)):
   ps,v=beam(i,opts);visits+=v;rows[f'{ids[i//2]}:{i%2}']=[dict(nodes=[f'{ids[j//2]}:{j%2}' for j in a],lags=list(b),score=round(c,8)) for a,b,c in ps]
  pred[str(width)]=rows;cost[str(width)]=dict(visits=visits,layouts=sum(map(len,rows.values())),options=sum(map(len,opts)))
 (out/'layouts.json').write_text(json.dumps(pred,separators=(',',':'))+'\n');(out/'layouts.sha256').write_text(hashlib.sha256((out/'layouts.json').read_bytes()).hexdigest()+'  layouts.json\n');(out/'layout_cost.json').write_text(json.dumps(cost,indent=2)+'\n');print(cost,'elapsed',round(time.monotonic()-t,2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);generate(p.parse_args().out)
