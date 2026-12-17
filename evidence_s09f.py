"""Show held-out strip interiors and adjacent reference crops, without inpainting."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from strip_s09f import strips,cv
from scale_s09f import pitch
from eval_s09f import OUT,read
from blind_s09c1 import FONT

def draw(work,out):
    data=strips(work/'test.png')
    base=1-cv.imread(str(work/'ref.png'),0)/255.
    ratio=pitch(data)/pitch([base])
    ref=cv.resize(base.astype('f'),None,fx=ratio,fy=ratio,interpolation=cv.INTER_CUBIC)
    pos={int(r['src']):r for r in read(OUT/'skew_positions.csv')}
    pairs=read(OUT/'skew_pairs.csv')
    canvas=Image.new('RGB',(1260,840),'#F3F6F5')
    dr=ImageDraw.Draw(canvas)
    navy='#132F44'
    def t(x,y,v,size=25,c=navy,anchor='lm'):
        dr.text((x,y),v,fill=c,font=ImageFont.truetype(FONT,size),anchor=anchor)
    t(33,50,'RePaper   /   Druk bez liniatury',39)
    t(33,105,'Dwie pary wybrane po ocenie. Po lewej skany pasków, po prawej wzorzec.',26)
    for k,(a,b) in enumerate([(26,14),(19,24)]):
        x=30+608*k
        dr.rounded_rectangle((x,155,x+589,722),radius=15,fill=navy)
        r=next(r for r in pairs if int(r['src'])==a and int(r['dst'])==b)
        tag='1. miejsce' if int(r['rank'])==1 else 'poza piątką'
        t(x+23,197,f'{a} → {b}    /    '+tag,29,'#AFF6DB')
        t(x+152,250,'Paski',23,'white','mm');t(x+435,250,'Wzorzec',23,'white','mm')
        def crop(i):
            p=data[i-1]
            if int(pos[i]['flip']):p=p[::-1,::-1]
            y=534-round(float(pos[i]['dy']))
            return p[y:y+132,3:38]
        strip=np.hstack([crop(a),np.full((132,1),.42),crop(b)])
        mid=round((float(pos[a]['x'])+float(pos[b]['x']))/2)
        original=ref[534:666,mid-35:mid+36]
        for dx,im in [(45,strip),(329,original)]:
            patch=Image.fromarray(np.uint8(255*(1-im.clip(0,1))))
            canvas.paste(patch.resize((213,396),Image.Resampling.NEAREST),(x+dx,283))
    t(30,765,'Wycinki ustawiono według wzorca dopiero po zapisaniu list. Szara kreska rozdziela paski.',23)
    t(30,804,'To kontrola położenia. Nie uzupełniano liter ani nie oceniano zgodności piksel po pikselu.',23)
    canvas.save(out/'RePaper_S09f_paski.png')
if __name__=='__main__':draw(*map(Path,sys.argv[1:]))
