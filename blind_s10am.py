"""Key-enriched, new-retrieval diagnostic (not a top3 accuracy estimate)."""
import argparse,csv,json,hashlib,random
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw
from evaluate_s10al import directions,verify
from blind_s10al import fit_pair
from search_s10am import prepare
from rank_s10al import profiles
from perturb_s10aj import score

def run(src,out):
 verify(src,'key.sha256');verify(src,'predictions.sha256');verify(out,'predictions.sha256');p=json.loads((out/'predictions.json').read_text());old=json.loads((src/'predictions.json').read_text());h={v['id']:int(v['rect_h']) for v in csv.DictReader((src/'pieces.csv').open())};ref=defaultdict(list)
 for i,b,v,l in directions(json.loads((src/'key.json').read_text()),h):ref[i].append((b,v,l))
 def hit(i,o):return any(o['dst']==b and o['turn']==v and abs(o['lag']-l)<=28.6 for b,v,l in ref[i])
 # remove all unordered physical pairs from prior blind experiment
 used=set();roots=set();past=json.loads((src/'blind_mapping.json').read_text())
 for r in past.values():
  a=r['root'].split(':')[0];roots.add(a)
  for o in r['opts'].values():used.add(tuple(sorted((a,o['dst']))))
 rng=random.Random(2026121823);pools={k:[] for k in ('recover','preserve','unknown')};sample=[]
 for i,v in p.items():
  opts=old[i];base=opts[0] if opts else None
  if len(opts)<3:continue
  known=[]
  for o in v['base']:
   for a in o['variants']:
    for l in a['lags']:
     if l is None:continue
     z=dict(dst=o['dst'],turn=a['turn'],lag=l,score=o['score'])
     if hit(i,z):known.append(z)
  if hit(i,base):kind='preserve';rr=opts[:3]
  elif known and not any(hit(i,o) for o in opts):
   kind='recover';k=known[0]
   if k['dst']==base['dst']:continue # distinct physical options only
   rr=[base,k,next(o for o in opts[1:] if o['dst']!=k['dst'])]
  elif not known:kind='unknown';rr=opts[:3]
  else:continue
  pools[kind].append((i,rr))
 for k,n in [('recover',6),('preserve',2),('unknown',3)]:
  rng.shuffle(pools[k]);count=0
  for i,opts in pools[k]:
   a=i.split(':')[0];pairs={tuple(sorted((a,o['dst']))) for o in opts}
   if a in roots or pairs&used:continue
   roots.add(a);used|=pairs;sample.append((k,i,opts));count+=1
   if count==n:break
 rng.shuffle(sample);pan=out/'blind';pan.mkdir(exist_ok=True);mapping={};ids,ims=prepare(src);lookup={f'{a}:{t}':2*j+t for j,a in enumerate(ids) for t in (0,1)};L=[profiles(im,False)[1] for im in ims];R=[profiles(im,True)[1] for im in ims]
 def load(i,t):
  a=np.array(Image.open(src/'pieces'/f'{i}.png'));return a[::-1,::-1].copy() if t else a
 for j,(k,i,opts) in enumerate(sample,1):
  opts=[dict(o,leader=int(q==0)) for q,o in enumerate(opts)];rng.shuffle(opts);a,t=i.split(':');im=load(a,int(t));r=[]
  for o in opts:
   e=score(R[lookup[i]],L[lookup[f"{o['dst']}:{o['turn']}"]],o['lag']//2,min_rows=50);o['contour']=e['contour'] if e else None;r.append(fit_pair(im,load(o['dst'],o['turn']),o['lag']))
  w=max(x.width for x in r)+32;h0=max(x.height for x in r)+44;c=Image.new('RGB',(3*w,h0),'white');d=ImageDraw.Draw(c)
  for l,im in enumerate(r):d.text((l*w+12,8),chr(65+l),fill='black');c.paste(im,(l*w+16,30))
  name=f'{j:02}';c.save(pan/f'{name}.png');mapping[name]=dict(root=i,stratum=k,opts={chr(65+l):o for l,o in enumerate(opts)})
 (out/'blind_mapping.json').write_text(json.dumps(mapping,indent=2)+'\n');(out/'blind.sha256').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(out)}\n' for f in [out/'blind_mapping.json',*sorted(pan.glob('*.png'))]));print('sample',[(k,sum(v['stratum']==k for v in mapping.values())) for k in pools])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
