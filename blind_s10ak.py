"""Frozen diagnostic pair choices with independently scored proposal gates."""
from pathlib import Path
import random,sys
import numpy as np
from reciprocal_s10ab import load,write,digest,reference,hit
from perturb_s10aj import feature
from geometry_s10ac import paper,long_offset
from groups_s10ad import panel

def physical(a,b):return tuple(sorted((a//2,b//2)))
def verify(folder,manifest):
 for l in (folder/manifest).read_text().splitlines():
  h,n=l.split();assert digest(folder/n)==h,n

def generate(repo,out,aj,ah,ac):
 verify(aj,'frozen.sha256');verify(ah,'frozen.sha256')
 h=next(l.split()[0] for l in (ac/'pre.sha256').read_text().splitlines() if l.endswith('rectified_cv.npz'));assert digest(ac/'rectified_cv.npz')==h
 pred=load(aj/'predictions.json');ref=reference(repo/'docs/S09h/directions.csv');old=load(ah/'mapping.json');ex=set()
 for v in old.values():
  for o in v['options']:ex.add(physical(o['ids'][o['anchor']],o['ids'][-1]))
 with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
 m=[paper(i) for i in imgs];rng=random.Random(2026121821);pools={k:[] for k in ('recover','preserve','unknown')}
 for k,rows in pred.items():
  a=int(k);rr=ref.get(a,[]);valid=[r for r in rows if physical(a,r['dst']) not in ex and r['evidence'] is not None and long_offset(m[a],m[r['dst']],r['lag']) is not None]
  if len(valid)<3 or valid[0]!=rows[0]:continue
  known=[r for r in valid if hit(r,rr)];kind='preserve' if hit(valid[0],rr) else 'recover' if known else 'unknown'
  if kind=='recover':opts=[valid[0],known[0],next(r for r in valid[1:] if r!=known[0] and r['dst']//2 not in (valid[0]['dst']//2,known[0]['dst']//2))] if any(r!=known[0] and r['dst']//2 not in (valid[0]['dst']//2,known[0]['dst']//2) for r in valid[1:]) else []
  else:opts=[];seen=set();
  if kind!='recover':
   for r in valid:
    if r['dst']//2 not in seen:opts.append(r);seen.add(r['dst']//2)
    if len(opts)==3:break
  if len(opts)==3 and len({r['dst']//2 for r in opts})==3:pools[kind].append((a,opts))
 print('pools',{k:len(v) for k,v in pools.items()});mapping={};used=set(ex);chosen=[];roots=set()
 for k,n in [('recover',6),('preserve',3),('unknown',3)]:
  rng.shuffle(pools[k]);count=0
  for a,opts in pools[k]:
   pairs={physical(a,r['dst']) for r in opts}
   if pairs&used or a//2 in roots:continue
   roots.add(a//2);used.update(pairs);chosen.append((k,a,opts));count+=1
   if count==n:break
 rng.shuffle(chosen);(out/'panels').mkdir(parents=True,exist_ok=True)
 for i,(k,a,opts) in enumerate(chosen,1):
  opts=opts.copy();rng.shuffle(opts);name=f'{i:02}';mapping[name]={'root':a,'stratum':k,'options':{chr(65+j):r for j,r in enumerate(opts)}}
  panel(imgs,[dict(ids=[a,r['dst']],pos=[[0,0],[long_offset(m[a],m[r['dst']],r['lag']),r['lag']]]) for r in opts],out/'panels'/f'{name}.png')
 write(out/'mapping.json',mapping);write(out/'protocol.json',dict(gates=['contour','equal'],comparison='strictly greater; absent or abstain retains rank1',pool_counts={k:len(v) for k,v in pools.items()},counts={k:sum(z[0]==k for z in chosen) for k in pools},excluded_prior_pairs=len(ex),selection='key-enriched diagnostic; not population accuracy',source_hash=digest(aj/'predictions.json')))
 files=['mapping.json','protocol.json']+[str(p.relative_to(out)) for p in sorted((out/'panels').glob('*.png'))];(out/'frozen.sha256').write_text(''.join(f'{digest(out/n)}  {n}\n' for n in files))

def assess(repo,out):
 verify(out,'frozen.sha256');verify(out,'choices.sha256');ref=reference(repo/'docs/S09h/directions.csv');mapping=load(out/'mapping.json');choices=load(out/'choices.json');assert set(mapping)==set(choices);stats={k:dict(confirmed=0,gained=0,lost=0,changed=0) for k in ('base','agent','contour','equal')};rows={}
 for i,v in mapping.items():
  opts=v['options'];b=next(k for k,r in opts.items() if r['rank']==1);a=choices[i];assert a in (*opts,'X');a=b if a=='X' else a
  results={'base':b,'agent':a,**{f:a if feature(opts[a],f)>feature(opts[b],f) else b for f in ('contour','equal')}};known={k:bool(hit(r,ref.get(v['root'],[]))) for k,r in opts.items()};rows[i]=dict(stratum=v['stratum'],confirmed=known,choices=results)
  for mode,j in results.items():
   z=stats[mode];z['confirmed']+=known[j];z['gained']+=known[j] and not known[b];z['lost']+=known[b] and not known[j];z['changed']+=j!=b
 write(out/'result.json',dict(stats=stats,rows=rows));print(stats)
if __name__=='__main__':
 action=sys.argv[1];p=Path(sys.argv[2]);o=Path(sys.argv[3]);generate(p,o,*map(Path,sys.argv[4:])) if action=='generate' else assess(p,o)
