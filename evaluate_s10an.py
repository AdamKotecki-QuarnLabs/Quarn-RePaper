"""Evaluate sealed P3 proposals against a sealed partial independent key."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify
from search_s10an import TOLERANCE

def hit(opts,b,v,lag,mode,tol=TOLERANCE):
 found=False;aligned=False
 for o in opts:
  if o['dst']!=b:continue
  if mode=='one':ls=[o['lag']] if o['turn']==v else []
  else:ls=[l for a in o['variants'] if a['turn']==v and (mode=='both5' or o['turn']==v) for l in (a['lags'][:3] if mode=='same3' else a['lags']) if l is not None]
  found|=bool(ls);aligned|=any(abs(l-lag)<=tol for l in ls)
 return found,aligned

def run(folder,out):
 for manifest in ('key.sha256','matrix.sha256','predictions.sha256'):verify(out,manifest)
 load=lambda f:json.loads(f.read_text());p=load(out/'predictions.json');h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};rows=directions(load(out/'key.json'),h);stats={};detail=[]
 for pool in ('base','mixed','line','shape'):
  stats[pool]={}
  for k in (1,3,12,30,50):
   stats[pool][str(k)]={}
   for mode in ('one','same3','same5','both5'):
    rs=[hit(p[i][pool][:k],b,v,l,mode) for i,b,v,l in rows];stats[pool][str(k)][mode]=dict(identity=sum(int(a) for a,b in rs),aligned=sum(int(b) for a,b in rs),pairs_any=sum(rs[j][1] or rs[j+1][1] for j in range(0,len(rs),2)),pairs_both=sum(rs[j][1] and rs[j+1][1] for j in range(0,len(rs),2)))
 for i,b,v,l in rows:
  d=dict(root=i,dst=b,turn=v,reference_lag=l);d.update({a:dict(rank=next((k for k,o in enumerate(p[i][a],1) if o['dst']==b),None),one=hit(p[i][a],b,v,l,'one')[1],both5=hit(p[i][a],b,v,l,'both5')[1]) for a in ('base','mixed','line','shape')});detail.append(d)
 with np.load(out/'matrix.npz') as z:
  ids=list(z['ids']);S=z['S'];D=z['D'];oracle={}
  for k in (1,3,5):
   vals=[]
   for i,b,v,l in rows:
    u,t=i.split(':');ii=ids.index(u)*2+int(t);jj=ids.index(b)*2+v;ls=D[ii,jj,:k][np.isfinite(S[ii,jj,:k])];vals.append(any(abs(x-l)<=TOLERANCE for x in ls))
   oracle[str(k)]=sum(vals)
 sensitivity={str(t):{str(k):sum(hit(p[i]['base'][:k],b,v,l,'both5',t)[1] for i,b,v,l in rows) for k in (12,50)} for t in (5,10,15,20)}
 result=dict(directions=len(rows),physical_pairs=len(rows)//2,roots=len(set(x[0] for x in rows)),tolerance=TOLERANCE,stats=stats,known_pair_oracle=oracle,sensitivity=sensitivity,pool_count={a:sum(len(v[a]) for v in p.values()) for a in ('base','mixed','line','shape')});(out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n');(out/'details.json').write_text(json.dumps(detail,indent=2)+'\n');print('directions',len(rows),'oracle',oracle,'base',stats['base'],'sensitivity',sensitivity)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.folder,a.out)
