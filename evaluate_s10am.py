"""Compare breadth and alternative shifts against sealed development key."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify

def hits(opts,b,v,lag,mode):
 if mode=='one':return any(o['dst']==b and o['turn']==v for o in opts),any(o['dst']==b and o['turn']==v and abs(o['lag']-lag)<=28.6 for o in opts)
 found=False;aligned=False
 for o in opts:
  if o['dst']!=b:continue
  for a in o['variants']:
   if a['turn']!=v or (mode!='both5' and o['turn']!=v):continue
   lags=[l for l in (a['lags'][:3] if mode=='same3' else a['lags']) if l is not None];found|=bool(lags);aligned|=any(abs(l-lag)<=28.6 for l in lags)
 return found,aligned

def run(src,out):
 verify(src,'key.sha256');verify(src,'predictions.sha256');verify(out,'matrix.sha256');verify(out,'predictions.sha256');load=lambda p:json.loads(p.read_text());old=load(src/'predictions.json');p=load(out/'predictions.json');h={r['id']:int(r['rect_h']) for r in csv.DictReader((src/'pieces.csv').open())};rows=directions(load(src/'key.json'),h);assert set(p)==set(old)
 # exact ID, orientation and lag replay; floating roundoff irrelevant
 for i,r in old.items():assert [(x['dst'],x['turn'],x['lag']) for x in r]==[(x['dst'],x['turn'],x['lag']) for x in p[i]['base'][:12]],i
 stats={};detail=[]
 for pool in ('base','mixed','line','shape'):
  stats[pool]={}
  for k in (3,12,30,50):
   stats[pool][str(k)]={}
   for mode in ('one','same3','same5','both5'):
    rs=[hits(p[i][pool][:k],b,v,l,mode) for i,b,v,l in rows];stats[pool][str(k)][mode]=dict(identity=sum(int(a) for a,b in rs),aligned=sum(int(b) for a,b in rs),pairs_any=sum(rs[j][1] or rs[j+1][1] for j in range(0,len(rs),2)),pairs_both=sum(rs[j][1] and rs[j+1][1] for j in range(0,len(rs),2)))
 for (i,b,v,l) in rows:
  d=dict(root=i,dst=b,turn=v,reference_lag=l);d.update({a:dict(rank=next((k for k,o in enumerate(p[i][a],1) if o['dst']==b),None),one=hits(p[i][a],b,v,l,'one')[1],both5=hits(p[i][a],b,v,l,'both5')[1]) for a in ('base','mixed','line','shape')});detail.append(d)
 with np.load(out/'matrix.npz') as z:
  ids=list(z['ids']);S=z['S'];D=z['D'];oracle={}
  for k in (1,3,5):
   vals=[]
   for i,b,v,l in rows:
    u,t=i.split(':');ii=ids.index(u)*2+int(t);jj=ids.index(b)*2+v;ls=D[ii,jj,:k][np.isfinite(S[ii,jj,:k])];vals.append(any(abs(x-l)<=28.6 for x in ls))
   oracle[str(k)]=sum(vals)
 result=dict(directions=len(rows),physical_pairs=len(rows)//2,replay=True,stats=stats,known_pair_oracle=oracle,pool_count={a:sum(len(v[a]) for v in p.values()) for a in ('base','mixed','line','shape')},variant_count={a:sum(sum(len(set(l for l in w['lags'] if l is not None)) for w in o['variants']) for v in p.values() for o in v[a]) for a in ('base','mixed','line','shape')});(out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n');(out/'details.json').write_text(json.dumps(detail,indent=2)+'\n');print(result['known_pair_oracle']);print('BASE',stats['base']);print('MIXED',stats['mixed']);print('others 50',stats['line']['50'],stats['shape']['50'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
