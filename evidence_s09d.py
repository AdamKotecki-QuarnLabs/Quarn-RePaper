"""Illustrate a trace selected after evaluation, preserving source pixels and non-overlap."""
import numpy as np
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont
from ends_s08l2 import parts
from edges_s09a import read
from blind_s09c1 import FONT
from paper_s09d import OUT

def montage(folder,work):
    pieces=list(parts(folder));rng=np.random.default_rng(611)
    imgs={j+1:(pieces[k][1][::-1,::-1] if rng.integers(2) else pieces[k][1]) for j,k in enumerate(rng.permutation(len(pieces)))}
    keys=read(OUT.parent/'S09c2/a_key.csv')
    anchors={r['id']:int(r['flip']) for r in read(OUT.parent/'S08l2/anchors.csv') if r['anchor']=='1' and r['blocked']=='0'}
    flips={int(t['label']):int(t['flip'])^anchors[t['region']] for t in keys if t['region'] in anchors}
    pairs=read(OUT/'soft.csv')
    def chain(ids,filename):
        prev=None;pos=[];y=0;x=0
        for num in ids:
            arr=imgs[num]
            if flips[num]:arr=arr[::-1,::-1]
            if prev:
                p=next(r for r in pairs if int(r['src'])==prev and int(r['dst'])==num and r['side']==('L' if flips[prev] else 'R') and int(r['turn'])==flips[num]^flips[prev])
                assert 0<int(p['rank'])<=5
                y+=int(p['lag'])
                old,ox,oy=pos[-1]
                a=max(oy,y);b=min(y+len(arr),oy+len(old))
                m=old[a-oy:b-oy,:,3]>0;n=arr[a-y:b-y,:,3]>0
                x=ox+int((m.shape[1]-m[:,::-1].argmax(1)-n.argmax(1)).max())+1
            prev=num;pos.append((arr,x,y))
        low=min(y for im,x,y in pos);high=max(y+len(im) for im,x,y in pos)
        result=Image.new('RGB',(pos[-1][1]+117,high-low+57),'#172F42')
        d=ImageDraw.Draw(result)
        for k,(im,x,y) in zip(ids,pos):
            patch=Image.fromarray(im[:,:,[2,1,0,3]])
            result.paste(patch,(x+10,y-low+47),patch)
            d.text((x+58,21),str(k),fill='#b2fae4',font=ImageFont.truetype(FONT,17),anchor='mm')
        result.save(work/filename)
    chain([75,121,145,127,78],'chain.png')
    chain([73,157],'two.png')
    chain([14,23],'pair.png')
if __name__=='__main__':montage(*map(Path,sys.argv[1:]))
