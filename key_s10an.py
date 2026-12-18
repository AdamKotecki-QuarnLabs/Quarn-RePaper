"""Build and render candidate P3 reference joints; no predictions inspected."""
import argparse,csv,json,itertools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

def box(a,im):return np.array([a['x']-im.width*a['scale']/2,a['y']-im.height*a['scale']/2,a['x']+im.width*a['scale']/2,a['y']+im.height*a['scale']/2])
def relation(a,b,ia,ib,scale):
 A,B=box(a,ia),box(b,ib);return B[0]-A[2],min(A[3],B[3])-max(A[1],B[1]),(B[1]-A[1])/scale

def run(folder,refdir,out):
 z=json.loads((out/'registration.json').read_text());rr=[r for r in z['rows'] if r['agreement']];ims={r['id']:Image.open(folder/'pieces'/f"{r['id']}.png") for r in rr};res=[];refs={k:Image.open(refdir/f'p3-00{j}.jpg').convert('RGB') for k,j in [('original',3),('reconstructed',4)]}
 for a,b in itertools.permutations(rr,2):
  ia,ib=ims[a['id']],ims[b['id']];o,d=a['original'][0],a['reconstructed'][0];p,q=b['original'][0],b['reconstructed'][0]
  if p['x']<=o['x'] or q['x']<=d['x']:continue
  g,h,lag=relation(o,p,ia,ib,.337);G,H,lag2=relation(d,q,ia,ib,.260)
  if abs(g)>3 or abs(G)>4 or min(h/.337,H/.260)<54 or abs(lag-lag2)>20:continue
  res.append(dict(src=a['id'],src_turn=o['turn'],dst=b['id'],dst_turn=p['turn'],lag=round(lag,2),gap=round(g,2),recon_gap=round(G,2),overlap=round(h,2),recon_overlap=round(H,2),lag_delta=round(lag-lag2,2)))
 res.sort(key=lambda r:(r['src'],r['dst']));(out/'provisional_key.json').write_text(json.dumps(res,indent=2)+'\n');print('candidate pairs',len(res),flush=True);panels=out/'key_panels';panels.mkdir(exist_ok=True)
 lookup={r['id']:r for r in rr}
 for i,r in enumerate(res,1):
  a,b=lookup[r['src']],lookup[r['dst']];ia,ib=ims[r['src']],ims[r['dst']];ia=ia.rotate(180) if r['src_turn'] else ia;ib=ib.rotate(180) if r['dst_turn'] else ib
  c=Image.new('RGB',(480,250),'white');draw=ImageDraw.Draw(c);draw.text((3,2),f"{i:03}: {r['src']} / {r['dst']}   lag {r['lag']:+.1f}",fill='black')
  for j,k in enumerate(refs):
   p,q=box(a[k][0],ia),box(b[k][0],ib);x0,y0=np.minimum(p[:2],q[:2])-7;x1,y1=np.maximum(p[2:],q[2:])+7;bounds=(int(x0),int(y0),int(np.ceil(x1)),int(np.ceil(y1)));zoom=min(140/(x1-x0),210/(y1-y0));w,h=max(1,round((bounds[2]-bounds[0])*zoom)),max(1,round((bounds[3]-bounds[1])*zoom));raw=refs[k].crop(bounds).resize((w,h));v=ImageDraw.Draw(raw)
   for bb,col in [(p,'red'),(q,'blue')]:v.rectangle(tuple((bb-np.array([bounds[0],bounds[1]]*2))*zoom),outline=col,width=1)
   c.paste(raw,(160*j,36));draw.text((160*j,20),k,fill='black')
   if j==0:
    u=Image.new('RGBA',(w,h),'white')
    for im,bb in ((ia,p),(ib,q)):
     im=im.resize((max(1,round((bb[2]-bb[0])*zoom)),max(1,round((bb[3]-bb[1])*zoom))));u.alpha_composite(im,(round((bb[0]-bounds[0])*zoom),round((bb[1]-bounds[1])*zoom)))
    c.paste(u.convert('RGB'),(320,36));draw.text((320,20),'pieces',fill='black')
  c.save(panels/f'{i:03}.png')
 for start in range(0,len(res),12):
  n=min(12,len(res)-start);im=Image.new('RGB',(960,250*((n+1)//2)), '#ddd')
  for j in range(n):im.paste(Image.open(panels/f'{start+j+1:03}.png'),((j%2)*480,(j//2)*250))
  im.save(out/f'key_audit{start//12}.png')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('refdir',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.folder,a.refdir,a.out)
