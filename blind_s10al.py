"""Diagnostic key-enriched sample, blind evaluator sees only anonymous pair panels."""
import argparse,csv,json,hashlib,random
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw
from evaluate_s10al import directions,verify

def fit_pair(a,b,lag):
 ma=a[:,:,3]>0;mb=b[:,:,3]>0;y=np.arange(max(0,lag),min(len(a),len(b)+lag));ok=(ma[y].sum(1)>25)&(mb[y-lag].sum(1)>25);y=y[ok]
 dx=int(np.median(ma.shape[1]-1-ma[y,::-1].argmax(1)-mb[y-lag].argmax(1)+1)) if len(y) else a.shape[1];x0=min(0,dx);y0=min(0,lag);x1=max(a.shape[1],dx+b.shape[1]);y1=max(len(a),lag+len(b));c=Image.new('RGBA',(x1-x0,y1-y0),'white');c.alpha_composite(Image.fromarray(a),(-x0,-y0));c.alpha_composite(Image.fromarray(b),(dx-x0,lag-y0));return c.convert('RGB')
def run(folder):
 verify(folder,'predictions.sha256');verify(folder,'key.sha256');p=json.loads((folder/'predictions.json').read_text());h={v['id']:int(v['rect_h']) for v in csv.DictReader((folder/'pieces.csv').open())};keys=directions(json.loads((folder/'key.json').read_text()),h);ref=defaultdict(list)
 for i,b,v,l in keys:ref[i].append((b,v,l))
 def hit(i,o):return any(o['dst']==b and o['turn']==v and abs(o['lag']-l)<=28.6 for b,v,l in ref[i])
 pools={'recover':[],'preserve':[],'unknown':[]};rng=random.Random(2026121822);used=set();roots=set();sample=[]
 for i,opts in p.items():
  if len(opts)<3:continue
  known=[o for o in opts if hit(i,o)];kind='preserve' if hit(i,opts[0]) else 'recover' if known else 'unknown';a=[opts[0],known[0],next(o for o in opts[1:] if o!=known[0])] if kind=='recover' else opts[:3];pools[kind].append((i,a))
 for k,n in [('recover',4),('preserve',2),('unknown',3)]:
  rng.shuffle(pools[k]);count=0
  for i,opts in pools[k]:
   src=i.split(':')[0];pairs={tuple(sorted((src,o['dst']))) for o in opts}
   if src in roots or pairs&used:continue
   roots.add(src);used|=pairs;sample.append((k,i,opts));count+=1
   if count==n:break
 rng.shuffle(sample);pan=folder/'blind';pan.mkdir(exist_ok=True);mapping={}
 def load(i,t):
  a=np.array(Image.open(folder/'pieces'/f'{i}.png'));return a[::-1,::-1].copy() if t else a
 for j,(k,i,opts) in enumerate(sample,1):
  opts=opts.copy();rng.shuffle(opts);src,t=i.split(':');a=load(src,int(t));ims=[fit_pair(a,load(o['dst'],o['turn']),o['lag']) for o in opts];w=max(x.width for x in ims)+32;h0=max(x.height for x in ims)+44;c=Image.new('RGB',(3*w,h0),'white');d=ImageDraw.Draw(c)
  for l,im in enumerate(ims):d.text((l*w+12,8),chr(65+l),fill='black');c.paste(im,(l*w+16,30))
  name=f'{j:02}';c.save(pan/f'{name}.png');mapping[name]=dict(root=i,stratum=k,opts={chr(65+l):o for l,o in enumerate(opts)})
 (folder/'blind_mapping.json').write_text(json.dumps(mapping,indent=2)+'\n');(folder/'blind.sha256').write_text(''.join(f'{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(folder)}\n' for f in [folder/'blind_mapping.json',*sorted(pan.glob('*.png'))]));print('sample',[(k,sum(v['stratum']==k for v in mapping.values())) for k in pools])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);run(p.parse_args().folder)
