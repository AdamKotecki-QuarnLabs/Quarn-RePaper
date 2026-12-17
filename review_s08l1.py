"""Private D002 review with expanded context. Never assert a pixel target without consensus."""
from pathlib import Path
import base64,sys,json,io,csv,gzip
from collections import Counter
import cv2 as cv
import numpy as np
from context_s08l1 import jobs,panel,OUT,verify

def view(r,im,al):
    x,y=int(r['x']),int(r['y'])
    w=im.shape[1]
    variants=[(im,0,0),(al,int(r['old_x']),int(r['old_y']))]
    sides=[(int(r[k+'_x']),int(r[k+'_y'])) for k in ('left','right') if r[k+'_ok']=='True']
    if sides and r['status']!='split':
        dx,dy=np.rint(np.mean(sides,axis=0)).astype(int)
        variants.append((al,dx,dy))
    for src,dx,dy in variants:
        u=x+dx;v=y+dy
        origin=min(max(0,u-235),w-372)
        top=v-64
        if not (0<=origin<=u<=origin+340 and 0<=top<=len(src)-160):
            raise ValueError('Invalid context')
        yield src[top:top+160,origin:origin+372],int(u-origin),int(dx),int(dy)

def load(source,raw,folder):
    j=next(j for j in jobs(source,raw,folder) if j[3]['group']=='D2' and j[3]['doc']=='D002')
    im,_,al=panel(*j[:-1])
    with gzip.open(OUT/'D2_audit.csv.gz','rt') as f:
        rows=[r for r in csv.DictReader(f) if r['doc']=='D002']
    return im,al,rows

def draw(out,im,al,rows):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.pdfbase import pdfmetrics as fm
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
    from PIL import Image
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))
    W,H=1110,1270
    c=Canvas(str(out/'RePaper_D002_736.pdf'),pagesize=(W,H))
    c.setTitle('RePaper • D002 / 736 • Kontrola wzorca')
    blue='#102D43';teal='#00695D';red='#AB3227';grey='#465D6A'
    def rect(x,y,w,h,col,fill=True):
        c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(col));c.setLineWidth(2.6)
        c.rect(x,H-y-h,w,h,fill=int(fill),stroke=int(not fill))
    def t(x,y,s,n=23,b=False,col=blue):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<W-24,(x,s)
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,H-y,s)
    def photo(a,x,y,w,h):
        c.drawImage(ImageReader(Image.fromarray(a)),x,H-y-h,width=w,height=h)
    rect(0,0,W,157,blue)
    t(40,44,'REPAPER    /    AUDYT S08l.1      •      D2   /   D002      •      FRAGMENT 736',18,True,'#9AE8CE')
    t(40,112,'Program wybrał literę z wiersza wyżej',45,True,'#FFFFFF')
    t(40,200,'Ramka wskazuje badany fragment. Z prawej widać jego powiększenie.',24,False,grey)
    r=next(r for r in rows if r['window']=='736')
    labels=[('Paski 27 i 28','„this”  →  „s”',blue),('Błędny wzorzec S08l','„each”  →  „h”',red),
            ('Właściwy wiersz oryginału','„this”  →  „s”',teal)]
    for i,((a,u,dx,dy),(name,word,col)) in enumerate(zip(view(r,im,al),labels,strict=True)):
        y=248+i*282
        t(40,y,name,25,True,col);t(831,y,word,24,True,col)
        q=a[23:137]
        rect(40,y+14,744,228,'#dde4e7')
        photo(q,40,y+14,744,228)
        rect(40+u*2-3,y+14+82-3,70,70,col,False)
        photo(a[64:96,u:u+32],831,y+14,228,228)
        rect(831,y+14,228,228,col,False)
    rect(40,1082,1020,136,'#E6F3F0')
    t(62,1123,'Właściwy wiersz leży około 60 pikseli poniżej błędnego wycinka.',24,True,teal)
    t(62,1162,'Oba paski wskazują tę samą literę, lecz ich położenia różnią się o 7 px w poziomie',22)
    t(62,1192,'i 4 px w pionie. Wykluczyliśmy ten fragment z oceny pojedynczych pikseli.',22)
    t(40,1250,'DeepRec D2   •   D002.TIF po dopasowaniu globalnym   •   Wyłącznie skany, bez uzupełniania przez AI',17,False,grey)
    c.showPage();c.save()

def run(source,raw,folder,out):
    verify(source);out=Path(out)
    im,al,rows=load(source,raw,folder)
    draw(out,im,al,rows)
    entries=[]
    boards=[base64.b64encode(cv.imencode('.png',a,[cv.IMWRITE_PNG_COMPRESSION,6])[1]).decode() for a in (im,al)]
    for r in rows:
        views=[]
        for a,u,dx,dy in view(r,im,al):
            views.append([u,dx,dy,int(r['x'])+dx-u,int(r['y'])+dy-64])
        entries.append([int(r['window']),int(r['seam']),r['status'],int(r['usable']),views,
                        int(r['left_ok']=='True')+int(r['right_ok']=='True')])
    template=(OUT/'review.html').read_text()
    (out/'RePaper_D002_audyt.html').write_text(template.replace('DATA_ROWS',json.dumps(entries)).replace('DATA_BOARDS',json.dumps(boards)))
    with (out/'RePaper_S08l1_audyt.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['Zbiór','Dokument','Fragment','Styk','x','y','S08l dx','S08l dy','Lewy dx','Lewy dy',
                    'Prawy dx','Prawy dy','Ocena starej lokalizacji','Włączony do kontroli pikseli','Nowy dx','Nowy dy'])
        for g in ['D2','D3']:
            with gzip.open(OUT/f'{g}_audit.csv.gz','rt') as src:
                for r in csv.DictReader(src):
                    w.writerow([r[k] for k in ['group','doc','window','seam','x','y','old_x','old_y']]+
                        [r[s+'_'+j] if r[s+'_ok']=='True' else '' for s in ('left','right') for j in ('x','y')]+
                        [dict(near='blisko',displaced='duże przesunięcie',split='rozbieżne paski',
                              uncertain='niepewne',unresolved='brak dwóch wskazań')[r['status']],
                         'tak' if r['usable']=='1' else 'nie',r['new_x'],r['new_y']])

if __name__=='__main__':
    run(*sys.argv[1:])
