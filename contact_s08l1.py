"""Non-generative local first contact on the physical D002 strip masks. Diagnostic only."""
from context_s08l1 import jobs,panel,save,OUT
import numpy as np
from pathlib import Path
import sys

def contact(im,owner,pos,y1,y2):
    # No reference, learned pixels or knowledge of the desired character.
    left=owner[y1:y2]==pos
    right=owner[y1:y2]==pos+1
    if not (left.any(1)&right.any(1)).all():
        raise ValueError('Missing strip')
    a=left.shape[1]-1-left[:,::-1].argmax(1)
    b=right.argmax(1)
    gap=b-a-1
    delta=int(gap.min())
    assert delta>=0
    before=im[y1:y2]
    after=np.full_like(before,226)
    after[left]=before[left]
    rows,x=np.where(right)
    assert not left[rows,x-delta].any()
    after[rows,x-delta]=before[rows,x]
    assert np.array_equal(after[left],before[left]) and np.array_equal(after[rows,x-delta],before[right])
    return after,gap,delta

def run(source,raw,folder,out):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics as fm
    from reportlab.pdfbase.ttfonts import TTFont
    from PIL import Image
    job=next(j for j in jobs(source,raw,folder) if j[3]['group']=='D2' and j[3]['doc']=='D002')
    im,owner,al=panel(*job[:-1])
    out=Path(out)
    x,y=2306,2336
    logs=[]
    for h in [32,64,128,224,512,1024]:
        top=y+16-h//2
        a,g,k=contact(im,owner,27,top,top+h)
        mid=g[h//2-16:h//2+16]
        logs.append(dict(height=h,shift=k,minimum=int(mid.min()),median=float(np.median(mid)),
                         maximum=int(mid.max()),after_min=int(mid.min()-k),
                         after_median=float(np.median(mid)-k),after_max=int(mid.max()-k)))
        if h==224:
            local=a[h//2-40:h//2+40,x-58:x+66]
    save(OUT/'contact.csv',logs)
    assert logs[3]['shift']==7 and logs[3]['after_median']==2
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))
    c=Canvas(str(out/'RePaper_D002_styk.pdf'),pagesize=(1150,760))
    c.setTitle('RePaper • D002 / 736 • Pomiar przerwy')
    navy='#102D43';teal='#00695D';grey='#465D6A'
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,760-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=21,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<1130,(x,s)
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,760-y,s)
    rect(0,0,1150,134,navy)
    t(36,41,'REPAPER    /    D002    •    FRAGMENT 736     /     PASKI 27 I 28',18,True,'#9AE8CE')
    t(36,99,'Ile szczeliny znika po dosunięciu papieru?',39,True,'#FFFFFF')
    t(36,181,'Porównanie tego samego „s” w słowie „this”. Żaden piksel litery nie został dorysowany.',23)
    for i,(p,title,desc) in enumerate([(im[y-24:y+56,x-58:x+66],'Przed dosunięciem','Szczelina 8–10 px'),
          (local,'Po dosunięciu o 7 px','Szczelina 1–3 px'),
          (al[y+51-24:y+51+56,x-24-58:x-24+66],'Oryginał','Ten sam wiersz do kontroli')]):
        a=36+i*365
        t(a,243,title,24,True,teal if i==1 else navy)
        c.drawImage(ImageReader(Image.fromarray(p).resize((620,400),Image.Resampling.NEAREST)),a,760-267-220,341,220)
        t(a,525,desc,21,True,teal if i==1 else navy)
    rect(36,565,1070,141,'#E6F3F0')
    t(55,602,'Użyliśmy tylko obrysów obu pasków na odcinku o wysokości 224 pikseli.',23,True,teal)
    t(55,642,'Prawy pasek przesunęliśmy w lewo do pierwszego kontaktu. Nie zmienialiśmy pionu ani skali.',21)
    t(55,677,'Na dłuższym odcinku 1024 px paski już się stykają. Ta korekta ma wyłącznie lokalny sens.',21)
    t(36,740,'DeepRec D2    •    Granice pochodzą z masek. Pozostałe 1–3 px nie dowodzą utraty tuszu ani papieru.',18,False,grey)
    c.showPage();c.save()

if __name__=='__main__':
    run(*sys.argv[1:])
