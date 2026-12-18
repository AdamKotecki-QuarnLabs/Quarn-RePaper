"""Evaluate sealed wide-pool reranking; keys are partial, unknown is not false."""
import argparse,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(folder,keydir,out,tol):
 verify(keydir,'key.sha256');verify(out,'predictions.sha256');j=json.loads((out/'predictions.json').read_text());ids=j['ids'];scale=j['scale'];ix={k:i for i,k in enumerate(ids)};heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};rows=directions(json.loads((keydir/'key.json').read_text()),heights);rr=[(ix[i.split(':')[0]]*2+int(i.split(':')[1]),ix[b]*2+v,l*scale) for i,b,v,l in rows];t=tol*scale
 def hit(i,b,l,opts):return any(o['j']==b and abs(o['lag']-l)<=t for o in opts)
 base=[hit(i,b,l,j['predictions']['baseline'][i][:3]) for i,b,l in rr];result={};details=[]
 for m,rs in j['predictions'].items():
  stats={}
  for k in (1,3,12):
   if m=='context' and k>3:continue
   v=[hit(i,b,l,rs[i][:k]) for i,b,l in rr];stats[str(k)]=dict(aligned=sum(v),identity=sum(any(o['j']==b for o in rs[i][:k]) for i,b,l in rr),pairs_any=sum(v[x] or v[x+1] for x in range(0,len(v),2)),pairs_both=sum(v[x] and v[x+1] for x in range(0,len(v),2)))
   if k==3:stats['change_vs_base']=dict(recovered=sum(a and not b for a,b in zip(v,base)),lost=sum(b and not a for a,b in zip(v,base)))
  result[m]=stats
 for (i,b,l),(r,d,v,lag) in zip(rr,rows):details.append(dict(root=r,dst=d,turn=v,reference_lag=lag,**{m:next((k for k,o in enumerate(vv[i],1) if o['j']==b and abs(o['lag']-l)<=t),None) for m,vv in j['predictions'].items()}))
 coverage=[any(b==q and abs(l-s)<=t for q,s in j['coverage'][i]) for i,b,l in rr];allkey={(i,b):l for i,b,l in rr};n_layout=0;confirmed=0;both=0;unique=set()
 for i,rs in enumerate(j['predictions']['context']):
  for o in rs:
   if o['k'] is None:continue
   n_layout+=1;a=(i,o['j']);b=(o['j'],o['k']);q=a in allkey and abs(o['lag']-allkey[a])<=t;w=b in allkey and abs(o['lag2']-allkey[b])<=t
   if q:unique.add(a)
   if w:unique.add(b)
   confirmed+=q or w;both+=q and w
 res=dict(directions=len(rr),physical_pairs=len(rr)//2,roots=j['roots'],candidate_variants=j['count'],roots_with_candidates=sum(bool(v) for v in j['coverage']),coverage200=sum(coverage),identity200=sum(any(b==q for q,s in j['coverage'][i]) for i,b,l in rr),metrics=result,layout=dict(count=n_layout,at_least_one_confirmed=confirmed,both_confirmed=both,unique_confirmed_edges=len(unique)),elapsed=j['elapsed']);(out/'evaluation.json').write_text(json.dumps(res,indent=2)+'\n');(out/'details.json').write_text(json.dumps(details,indent=2)+'\n');print(json.dumps(res))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('keydir',type=Path);p.add_argument('out',type=Path);p.add_argument('tol',type=float);a=p.parse_args();run(a.folder,a.keydir,a.out,a.tol)
