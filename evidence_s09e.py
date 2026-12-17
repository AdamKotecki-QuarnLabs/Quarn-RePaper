"""Illustrate all corroborated short contacts. Source scans only, with visible separators."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from blind_s09c1 import FONT
from context_s09e import images,OUT
from edges_s09a import read
from score_s09c2 import physical
def draw(folder,out):
    imgs=images(folder)
    sign,_,_=physical(read(OUT.parent/'S09c2/a_key.csv'))
    rows=[r for r in read(OUT/'pairs.csv') if r['mode']=='combined' and r['axis']=='Y' and int(r['rank'])]
    pairs=sorted({(int(r['a']),int(r['b'])) for r in rows})
    assert len(pairs)==7
    bg='#102C40';green='#A0F2CD'
    im=Image.new('RGB',(1400,800),'#F3F6F5')
    dr=ImageDraw.Draw(im)
    def t(x,y,v,size=26,c=bg,anchor='lm'):
        dr.text((x,y),v,fill=c,font=ImageFont.truetype(FONT,size),anchor=anchor)
    t(32,45,'RePaper   /   DARPA     •     Siedem styków na krótkich bokach',37)
    t(34,98,'Na dole podano miejsce sąsiada w piątce, patrząc od górnego i od dolnego ścinka.',25)
    for k,(a,b) in enumerate(pairs):
        x=118+194*k
        dr.rounded_rectangle((x-91,147,x+91,678),12,fill=bg)
        t(x,181,f'{a}  +  {b}',25,green,'mm')
        def crop(i,top):
            p=imgs[2*i-2+sign[i]]
            v=p[-130:] if top else p[:130]
            block=Image.new('RGB',(97,130),bg)
            patch=Image.fromarray(v[:,:,[2,1,0,3]])
            block.paste(patch,(0,130-len(v) if top else 0),patch)
            return block.resize((151,202),Image.Resampling.NEAREST)
        im.paste(crop(a,True),(x-75,210));im.paste(crop(b,False),(x-75,419))
        dr.line((x-82,415,x+82,415),fill='#79B5C0',width=1)
        def slot(i):return next((r['rank'] for r in rows if int(r['src'])==i and {int(r['a']),int(r['b'])}=={a,b}),'–')
        t(x,649,f'↓ {slot(a)}     ↑ {slot(b)}',26,green,'mm')
    t(32,721,'Kreska zamiast numeru oznacza brak trafienia w danym kierunku. Powiększono końce ze skanu.',23)
    t(32,763,'Zestawienie po ocenie według ilustracji. Linia oddziela obrazy i nie oznacza ubytku papieru.',23)
    im.save(out/'RePaper_S09e_DARPA.png')
if __name__=='__main__':draw(*map(Path,sys.argv[1:]))
