"""Natural anonymous three-layout panels for future independent visual judgment; no keys."""
import argparse,json,hashlib,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from evaluate_s10al import verify

def run(folder,src,out,seed):
 verify(src,'predictions.sha256');d=json.loads((src/'predictions.json').read_text());ids=d['ids'];p=d['predictions'];scale=d['scale'];rng=random.Random(seed);out.mkdir(exist_ok=True,parents=True);candidates=list(range(len(ids)*2));rng.shuffle(candidates);mapping={};used=set();font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
 def image(i):
  a=Image.open(folder/'pieces'/f'{ids[i//2]}.png').convert('RGBA');return a.rotate(180) if i%2 else a
 for i in candidates:
  rows=p['context'][i];local=p['combined'][i][:3]
  if i//2 in used or len(rows)!=3 or any(q['k'] is None for q in rows) or {q['j']//2 for q in rows}=={q['j']//2 for q in local}:continue
  a=np.array(image(i));m=a[:,:,3]>128;w=a.shape[1];m[:,:max(2,round(w*.2))]=False;m[:,min(w-2,round(w*.8)):]=False
  if ((a[:,:,1]<120)&m).sum()/max(1,m.sum())<.02:continue
  used.add(i//2);rows=rows.copy();rng.shuffle(rows);case=f'{len(mapping)+1:02}';mapping[case]=dict(root=i,options=rows,ids=ids[i//2]);can=Image.new('RGB',(960,520),'#eeeae5');dr=ImageDraw.Draw(can)
  rendered=[]
  for n,o in enumerate(rows):
   nodes=[i,o['j'],o['k']];ys=[0,round(o['lag']/scale),round((o['lag']+o['lag2'])/scale)];imgs=[image(j) for j in nodes];lo=min(ys);hi=max(y+im.height for y,im in zip(ys,imgs));width=sum(a.width for a in imgs);b=Image.new('RGBA',(width,hi-lo),(210,210,210,255));x=0
   for y,im in zip(ys,imgs):b.alpha_composite(im,(x,y-lo));x+=im.width
   rendered.append(b)
  factor=min(300/max(b.width for b in rendered),455/max(b.height for b in rendered),1.)
  for n,b in enumerate(rendered):
   b=b.resize((max(1,round(b.width*factor)),max(1,round(b.height*factor))));cx=320*n+(320-b.width)//2;can.paste(b.convert('RGB'),(cx,45));dr.text((320*n+15,8),chr(65+n),font=font,fill='#232b36')
  can.save(out/f'{case}.png');
  if len(mapping)==6:break
 f=out/'mapping.json';f.write_text(json.dumps(mapping,indent=2)+'\n');(out/'mapping.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  mapping.json\n');print(len(mapping))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('src',type=Path);p.add_argument('out',type=Path);p.add_argument('seed',type=int);a=p.parse_args();run(a.folder,a.src,a.out,a.seed)
