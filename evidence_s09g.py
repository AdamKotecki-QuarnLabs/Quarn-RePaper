"""Diagnostic juxtaposition of measured vertical displacements and reference."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from blind_s09c1 import FONT
from scale_s09f import pitch,cv
from eval_s09g import read,key,strips,OUT,sys

def draw(folder,out):
    pos,queries=key();data=strips(folder/'test.png')
    base=1-cv.imread(str(folder/'ref.png'),0)/255.
    ratio=pitch(data)/pitch([base])
    ref=cv.resize(base.astype('f'),None,fx=ratio,fy=ratio,interpolation=cv.INTER_CUBIC)
    results=read(OUT/'pairs.csv')
    navy='#142E44';teal='#00695D'
    page=Image.new('RGB',(1490,1040),'#F3F6F5')
    dr=ImageDraw.Draw(page)
    def label(x,y,v,size=25,c=navy,anchor='lm'):
        dr.text((x,y),v,fill=c,font=ImageFont.truetype(FONT,size),anchor=anchor)
    label(45,53,'RePaper    /    O jeden wiersz za daleko',41)
    label(46,111,'Dwie pary z tej samej strony. W każdej kolumnie widać ten sam fragment lewego paska.',26)
    for k,(a,b) in enumerate([(19,24),(26,14)]):
        x=35+k*718
        dr.rounded_rectangle((x,160,x+700,888),18,fill=navy)
        label(x+28,211,f'Paski {a} i {b}',32,'#AFF6DB')
        def crop(i,y):
            p=data[i-1]
            if int(pos[i]['flip']):p=p[::-1,::-1]
            return p[y:y+148,3:38]
        start=534
        y=start-round(float(pos[a]['dy']))
        mid=round((float(pos[a]['x'])+float(pos[b]['x']))/2)
        for t,mode in enumerate(('baseline','cnn','ref')):
            if mode=='ref':
                tile=ref[start:start+148,mid-35:mid+36];err='';tag='Wzorzec'
            else:
                r=next(r for r in results if r['scope']=='blind30' and r['mode']==mode and int(r['src'])==a and int(r['dst'])==b)
                tile=np.hstack([crop(a,y),np.full((148,1),.43),crop(b,y-int(r['lag']))])
                err=(f"{float(r['error']):+.1f} px").replace('.',',')
                tag='S09f' if t==0 else 'S09g'
            dx=x+19+224*t
            label(dx+106,277,tag,26,'white','mm')
            patch=Image.fromarray(np.uint8(255*(1-tile.clip(0,1))))
            page.paste(patch.resize((213,444),Image.Resampling.NEAREST),(dx,310))
            label(dx+106,790,err if t<2 else 'odniesienie',24,'#FFD6AE' if t==0 else '#AFF6DB','mm')
        label(x+27,847,'S09g   /   '+('24 wskazał 19 na pierwszym miejscu.' if k==0 else 'Para poza piątką w obu kierunkach.'),25,'white')
    label(40,941,'Liczby pokazują błąd przesunięcia w pionie względem wzorca. Szara kreska rozdziela paski.',26)
    label(40,995,'Pary wybrano po ocenie. Pokazujemy też wyrównanie par, które nie weszły do piątki.',26)
    page.save(out/'RePaper_S09g_paski.png')
if __name__=='__main__':draw(*map(Path,sys.argv[1:]))
