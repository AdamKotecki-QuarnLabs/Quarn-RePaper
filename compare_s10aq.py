"""Post-test paired change vs S10ap blend; key remains partial."""
import argparse,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(folder,keydir,out,old,tol):
 for p,m in [(keydir,'key.sha256'),(out,'predictions.sha256'),(old,'predictions.sha256')]:verify(p,m)
 p=json.loads((out/'predictions.json').read_text());q=json.loads((old/'predictions.json').read_text());assert p['ids']==q['ids'];assert [[(t['j'],t['lag']) for t in s] for s in p['predictions']['old_blend']]==[[(t['j'],t['lag']) for t in s] for s in q['predictions']['blend']];ids=p['ids'];ix={k:i for i,k in enumerate(ids)};scale=p['scale'];h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};r=directions(json.loads((keydir/'key.json').read_text()),h);rr=[(ix[i.split(':')[0]]*2+int(i.split(':')[1]),ix[b]*2+v,l*scale) for i,b,v,l in r];t=tol*scale
 def hits(rs,k):return [any(o['j']==b and abs(o['lag']-l)<=t for o in rs[i][:k]) for i,b,l in rr]
 res={}
 for mode,rs in p['predictions'].items():
  res[mode]={}
  for k in (1,3,12):
   a=hits(rs,k);b=hits(p['predictions']['old_blend'],k);res[mode][str(k)]=dict(recovered=sum(x and not y for x,y in zip(a,b)),lost=sum(y and not x for x,y in zip(a,b)),unchanged=sum(x and y for x,y in zip(a,b)))
 (out/'paired_change.json').write_text(json.dumps(res,indent=2)+'\n');print({k:v for k,v in res.items() if k.startswith('new')})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('paths',nargs=4,type=Path);p.add_argument('tol',type=float);a=p.parse_args();run(*a.paths,a.tol)
