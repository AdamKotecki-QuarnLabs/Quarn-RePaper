"""Real partial-key test after model and reranking sealed; no tuning."""
import argparse,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(folder,keydir,out,modeldir,tol):
 verify(keydir,'key.sha256');verify(out,'predictions.sha256');verify(modeldir,'model.sha256');j=json.loads((out/'predictions.json').read_text());m=json.loads((modeldir/'model.json').read_text());ids=j['ids'];scale=j['scale'];ix={k:i for i,k in enumerate(ids)};heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};key=json.loads((keydir/'key.json').read_text());assert {r[k] for r in key for k in ('src','dst')}<=set(m['exclude']);rows=directions(key,heights);rr=[(ix[i.split(':')[0]]*2+int(i.split(':')[1]),ix[b]*2+v,l*scale) for i,b,v,l in rows];t=tol*scale
 def hit(i,b,l,opts):return any(o['j']==b and abs(o['lag']-l)<=t for o in opts)
 base=[hit(i,b,l,j['predictions']['baseline'][i][:3]) for i,b,l in rr];result={};details=[]
 for mode,rs in j['predictions'].items():
  stats={}
  for k in (1,3,12):
   v=[hit(i,b,l,rs[i][:k]) for i,b,l in rr];stats[str(k)]=dict(aligned=sum(v),identity=sum(any(o['j']==b for o in rs[i][:k]) for i,b,l in rr),pairs_any=sum(v[x] or v[x+1] for x in range(0,len(v),2)),pairs_both=sum(v[x] and v[x+1] for x in range(0,len(v),2)))
   if k==3:stats['change_vs_base']=dict(recovered=sum(a and not b for a,b in zip(v,base)),lost=sum(b and not a for a,b in zip(v,base)))
  result[mode]=stats
 res=dict(directions=len(rr),candidate_variants=j['count'],elapsed=j['elapsed'],metrics=result);(out/'evaluation.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('keydir',type=Path);p.add_argument('out',type=Path);p.add_argument('modeldir',type=Path);p.add_argument('tol',type=float);a=p.parse_args();run(a.folder,a.keydir,a.out,a.modeldir,a.tol)
