"""Enriched visual diagnostic; oracle inclusion solely for measuring choice, not prediction."""
import argparse,csv,json,hashlib,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from evaluate_s10al import directions,verify

def run(folder,src,keydir,natural,out,tol,seed):
 verify(src,'predictions.sha256');verify(keydir,'key.sha256');verify(natural,'mapping.sha256');d=json.loads((src/'predictions.json').read_text());ids=d['ids'];idx={x:i for i,x in enumerate(ids)};scale=d['scale'];t=tol*scale;P=d['predictions'];h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};r=directions(json.loads((keydir/'key.json').read_text()),h);used={v['root']//2 for v in json.loads((natural/'mapping.json').read_text()).values()};rng=random.Random(seed);rng.shuffle(r);controls=[];recovery=[]
 for root,b,v,lag in r:
  a,u=root.split(':');i=2*idx[a]+int(u);j=2*idx[b]+v;l=lag*scale
  if i//2 in used:continue
  matches=[s for q,s in d['coverage'][i] if q==j and abs(s-l)<=t]
  if not matches:continue
  base=P['baseline'][i][0];known=base['j']==j and abs(base['lag']-l)<=t
  if known:controls.append((i,j,base['lag'],'preservation'))
  elif not any(o['j']==j and abs(o['lag']-l)<=t for o in P['baseline'][i][:3]):recovery.append((i,j,min(matches,key=lambda s:abs(s-l)),'recovery'))
 pool=controls[:2]+recovery+controls[2:];mapping={};font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
 def image(i):
  a=Image.open(folder/'pieces'/f'{ids[i//2]}.png').convert('RGBA');return a.rotate(180) if i%2 else a
 for i,j,lag,kind in pool:
  if i//2 in used:continue
  base=P['baseline'][i][0];opts=[dict(j=j,lag=lag,known=True)];seen={j//2}
  for o in [base]+P['combined'][i]:
   if o['j']//2 not in seen:opts.append(dict(j=o['j'],lag=o['lag'],known=False));seen.add(o['j']//2)
   if len(opts)==3:break
  if len(opts)!=3:continue
  for o in opts:
   w=next((x for x in P['combined'][o['j']] if x['j']//2 not in (i//2,o['j']//2)),None);o['k']=w['j'] if w else None;o['lag2']=w['lag'] if w else None;o['base']=o['j']==base['j'] and o['lag']==base['lag']
  if not all(o['k'] is not None for o in opts):continue
  rng.shuffle(opts);case=f'{len(mapping)+1:02}';mapping[case]=dict(root=i,options=opts,kind=kind);used.add(i//2);can=Image.new('RGB',(960,520),'#eeeae5');dr=ImageDraw.Draw(can);rendered=[]
  for o in opts:
   imgs=[image(q) for q in (i,o['j'],o['k'])];ys=[0,round(o['lag']/scale),round((o['lag']+o['lag2'])/scale)];lo=min(ys);hi=max(y+a.height for y,a in zip(ys,imgs));b=Image.new('RGBA',(sum(a.width for a in imgs),hi-lo),(210,210,210,255));x=0
   for y,im in zip(ys,imgs):b.alpha_composite(im,(x,y-lo));x+=im.width
   rendered.append(b)
  factor=min(300/max(b.width for b in rendered),455/max(b.height for b in rendered),1.)
  for n,b in enumerate(rendered):
   b=b.resize((max(1,round(b.width*factor)),max(1,round(b.height*factor))));can.paste(b.convert('RGB'),(320*n+(320-b.width)//2,45));dr.text((320*n+15,8),chr(65+n),font=font,fill='#232b36')
  can.save(out/f'{case}.png')
  if len(mapping)==6:break
 f=out/'mapping.json';f.write_text(json.dumps(mapping,indent=2)+'\n');(out/'mapping.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  mapping.json\n');print('count',len(mapping), 'controls',sum(x['kind']=='preservation' for x in mapping.values()))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('src',type=Path);p.add_argument('keydir',type=Path);p.add_argument('natural',type=Path);p.add_argument('out',type=Path);p.add_argument('tolerance',type=float);p.add_argument('seed',type=int);a=p.parse_args();run(a.folder,a.src,a.keydir,a.natural,a.out,a.tolerance,a.seed)
