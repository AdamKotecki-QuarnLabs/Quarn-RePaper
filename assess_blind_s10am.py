"""Assess new-retrieval sample after choices frozen; unknown remains unknown."""
import argparse,collections,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(src,out):
 for folder,files in ((src,['key.sha256','predictions.sha256']),(out,['predictions.sha256','blind.sha256','choices.sha256'])):
  for f in files:verify(folder,f)
 def load(p):return json.loads(p.read_text())
 h={r['id']:int(r['rect_h']) for r in csv.DictReader((src/'pieces.csv').open())};ref=collections.defaultdict(list)
 for i,j,t,l in directions(load(src/'key.json'),h):ref[i].append((j,t,l))
 choices=load(out/'choices.json');mapping=load(out/'blind_mapping.json');assert set(choices)==set(mapping);details=[];stats={k:dict(confirmed=0,gained=0,lost=0,changed=0) for k in ['base','agent','contour']}
 for i,v in mapping.items():
  opts=v['opts'];b=next(k for k,o in opts.items() if o['leader']);a=choices[i];assert a in (*opts,'X');a=b if a=='X' else a
  def score(o):return o['contour'] if o['contour'] is not None else -1
  g=a if score(opts[a])>score(opts[b]) else b
  def hit(o):return any(o['dst']==j and o['turn']==t and abs(o['lag']-l)<=28.6 for j,t,l in ref[v['root']])
  known={k:hit(o) for k,o in opts.items()};ds={'base':b,'agent':a,'contour':g};details.append(dict(id=i,kind=v['stratum'],known=known,choices=ds))
  for mode,j in ds.items():
   z=stats[mode];z['confirmed']+=known[j];z['gained']+=known[j] and not known[b];z['lost']+=known[b] and not known[j];z['changed']+=j!=b
 (out/'blind_result.json').write_text(json.dumps(dict(stats=stats,details=details),indent=2)+'\n');print(stats)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
