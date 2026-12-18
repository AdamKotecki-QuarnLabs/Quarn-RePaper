"""Render reference candidate panels before looking at predictions."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from key_s10an import box

def run(folder,refdir,out):
    z=json.loads((out/'registration.json').read_text());lookup={r['id']:r for r in z['rows']};pairs=json.loads((out/'provisional_key.json').read_text())
    refs={'original':Image.open(out/'original_aligned.png').convert('RGB'),'reconstructed':Image.open(refdir/'p4-004.jpg').convert('RGB')}
    panels=out/'panels';panels.mkdir(exist_ok=True)
    for i,r in enumerate(pairs,1):
        a,b=lookup[r['src']],lookup[r['dst']]
        ia,ib=(Image.open(folder/'pieces'/f"{r[k]}.png").rotate(180*r[t]) for k,t in [('src','src_turn'),('dst','dst_turn')])
        c=Image.new('RGB',(480,240),'white');draw=ImageDraw.Draw(c);draw.text((3,2),f"{i:03}: {r['src']} / {r['dst']}   lag {r['lag']:+.1f}",fill='black')
        for j,k in enumerate(refs):
            p,q=box(a[k][0],ia),box(b[k][0],ib)
            x0,y0=np.minimum(p[:2],q[:2])-5;x1,y1=np.maximum(p[2:],q[2:])+5
            bounds=(int(x0),int(y0),int(np.ceil(x1)),int(np.ceil(y1)))
            zoom=min(155/(bounds[2]-bounds[0]),200/(bounds[3]-bounds[1]))
            w,h=max(1,round((bounds[2]-bounds[0])*zoom)),max(1,round((bounds[3]-bounds[1])*zoom))
            raw=refs[k].crop(bounds).resize((w,h));v=ImageDraw.Draw(raw)
            for bb,col in [(p,'red'),(q,'blue')]:v.rectangle(tuple((bb-np.array([bounds[0],bounds[1]]*2))*zoom),outline=col,width=1)
            c.paste(raw,(160*j,36));draw.text((160*j,20),k,fill='black')
            if j==0:
                u=Image.new('RGBA',(w,h),'white')
                for im,bb in ((ia,p),(ib,q)):
                    im=im.resize((max(1,round((bb[2]-bb[0])*zoom)),max(1,round((bb[3]-bb[1])*zoom))))
                    u.alpha_composite(im,(round((bb[0]-bounds[0])*zoom),round((bb[1]-bounds[1])*zoom)))
                c.paste(u.convert('RGB'),(320,36));draw.text((320,20),'pieces',fill='black')
        c.save(panels/f'{i:03}.png')
    for start in range(0,len(pairs),12):
        n=min(12,len(pairs)-start);im=Image.new('RGB',(960,240*((n+1)//2)), '#ddd')
        for j in range(n):im.paste(Image.open(panels/f'{start+j+1:03}.png'),((j%2)*480,(j//2)*240))
        im.save(out/f'audit{start//12}.png')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('folder','refdir','out'):p.add_argument(x,type=Path)
    a=p.parse_args();run(a.folder,a.refdir,a.out)
