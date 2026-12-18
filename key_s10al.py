"""Provisional two-reference lateral key. No algorithm predictions or candidate ranks."""
import argparse,csv,json,hashlib,itertools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

def box(a,im):
 return [a['x']-im.width*a['scale']/2,a['y']-im.height*a['scale']/2,a['x']+im.width*a['scale']/2,a['y']+im.height*a['scale']/2]
def relation(a,b,ia,ib):
 A,B=box(a,ia),box(b,ib);dy=b['y']-a['y'];gap=B[0]-A[2];overlap=min(A[3],B[3])-max(A[1],B[1]);return gap,overlap,(B[1]-A[1])/.132

def run(folder):
 rows=json.loads((folder/'registration.json').read_text());rr=[r for r in rows if r['accepted']];ims={r['id']:Image.open(folder/'pieces'/f"{r['id']}.png") for r in rr};out=[]
 for a,b in itertools.permutations(rr,2):
  ia,ib=ims[a['id']],ims[b['id']];o,d=a['official'],a['duke'];p,q=b['official'],b['duke']
  if p['x']<=o['x'] or q['x']<=d['x']:continue
  g,h,lag=relation(o,p,ia,ib);G,H,lag2=relation(d,q,ia,ib)
  if abs(g)>1.65 or abs(G)>2.8 or min(h,H/1.26)<16 or abs(lag-lag2/1.26)>32:continue
  out.append(dict(src=a['id'],src_turn=o['turn'],dst=b['id'],dst_turn=p['turn'],lag=round(lag,2),gap=round(g,2),duke_gap=round(G,2),overlap=round(h,2),duke_overlap=round(H,2),lag_delta=round(lag-lag2/1.26,2)))
 out.sort(key=lambda r:(r['src'],r['dst']));(folder/'provisional_key.json').write_text(json.dumps(out,indent=2)+'\n');print('candidate pairs',len(out))
 # Render pair using independent reference geometry; labels visible for manual auditing only.
 panels=folder/'key_panels';panels.mkdir(exist_ok=True)
 for i,r in enumerate(out,1):
  a=next(x for x in rr if x['id']==r['src']);b=next(x for x in rr if x['id']==r['dst']);a,b=a['official'],b['official'];ia,ib=ims[r['src']],ims[r['dst']];ia=ia.rotate(180) if r['src_turn'] else ia;ib=ib.rotate(180) if r['dst_turn'] else ib
  p,q=box(a,ia),box(b,ib);x0=min(p[0],q[0]);y0=min(p[1],q[1]);x1=max(p[2],q[2]);y1=max(p[3],q[3]);zoom=5;c=Image.new('RGBA',(round((x1-x0)*zoom)+20,round((y1-y0)*zoom)+20),'white')
  for im,bb in ((ia,p),(ib,q)):
   im=im.resize((max(1,round((bb[2]-bb[0])*zoom)),max(1,round((bb[3]-bb[1])*zoom))));c.alpha_composite(im,(round((bb[0]-x0)*zoom)+10,round((bb[1]-y0)*zoom)+10))
  c.convert('RGB').save(panels/f'{i:03}.png')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);run(p.parse_args().folder)
