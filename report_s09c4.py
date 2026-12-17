"""One-page summary of blind neighbor retrieval."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from score_s09c4 import OUT,table as getdata


def report(work,out):
    fonts()
    results=json.loads((OUT/'reciprocal.json').read_text())
    c=Canvas(str(out/'RePaper_S09c4_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Pięciu kandydatów na sąsiada')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09c.4      •      17.12.2026',17,True,'#9AE8CE')
        t(875,43,'0'+str(no)+'  /  01',17,True,white)
        t(36,101,title,36,True,white)
    def foot(s):
        box(38,1219,914,2,'#D6E4E6')
        t(38,1255,s,16,False,grey)
        c.showPage()
    def photo(im,x,y,w,h):
        scale=min(w/im.width,h/im.height)
        pw,ph=im.width*scale,im.height*scale
        c.drawImage(ImageReader(im),x+(w-pw)/2,1290-y-ph,pw,ph)
    def lines(y,ss,size=19,dy=32):
        for k,s in enumerate(ss):t(38,y+k*dy,s,size)
    def table(y,rows,xs):
        for j,row in enumerate(rows):
            top=y+54*j
            box(38,top,914,52,navy if not j else mint if j%2 else '#F0F5F7')
            for k,(x,s) in enumerate(zip(xs,row,strict=True)):
                assert fm.stringWidth(str(s),'B',18)+x < (xs+[962])[k+1]-5,str(s)
                t(x,top+34,str(s),18,j==0 or k==0,white if not j else navy)
    def pct(q):
        return ('%.1f'%(100*q)).replace('.',',')+'%' if q!=None else '—'
    a=results['plates'];b=results['native']
    head(1,'Czy właściwy sąsiad jest w pierwszej piątce?')
    t(38,180,'Dziesięć stron polskiej umowy • 4312 ścinków • wirtualne cięcie 4 × 38 mm',22,True)
    lines(222,['Algorytm dostał osobne obrazy bez oryginału, numerów stron, pozycji i zwrotów.',
               'Dłuższa oś była pionowa. Sprawdziliśmy numer sąsiada, bok i względny obrót.'])
    box(38,296,914,122,mint)
    for k,(z,label) in enumerate([('83,5%','choć jeden trafiony sąsiad'),('73,7%','po wykluczeniu remisów¹'),('57,9%','wszystkich kierunków')]):
        x=58+k*294
        t(x,353,z,37,True,teal);t(x,390,label,18,True)
    lines(462,['W wariancie wzajemnym dla 3600 z 4309 ścinków z obecnym sąsiadem znaleźliśmy',
               'przynajmniej jedno trafienie. Pierwsza wersja uzyskała 3111. Obie sprawdzono na tych',
               'samych planszach. 11 159 styków ocenionych w obie strony daje 22 318 kierunków.'],18)
    t(38,586,'Jaki odsetek skierowanych styków odzyskaliśmy?',23,True)
    rows=[['Obraz i budżet','Z drukiem','Słaby druk','Wszystkie']]
    for name,u,field in [('Plansze 57% · 5 na ścinek',a,'hit5'),('Pełny rozmiar · 5 na ścinek',b,'hit5'),('Plansze 57% · 5 na każdy bok',a,'side5')]:
        rows.append([name]+[pct(u[k][field]/u[k]['total']) for k in ('all_ink','all_faint','all')])
    table(619,rows,[55,496,654,814])
    lines(876,['Z drukiem oznacza co najmniej 5 ciemnych pikseli po lewej lub górnej stronie styku.',
               '¹ Pomijamy trafienia zależne od kolejności równych ocen na granicy piątego miejsca.'],17)
    box(38,963,914,213,'#FFF1E4')
    t(57,1004,'Co stało się na fizycznych ścinkach DARPA?',22,True,'#843518')
    for j,line in enumerate(['W symulacji 453 kształty powtarzały się od 7 do 10 razy. Na skanie 189 różnych','ścinków algorytm odrzucił wszystkie pary na etapie porównywania kształtu.','W osobnej próbie dostosowanej do papieru trafiliśmy 3 ze 132 znanych kierunków,','a z piątką na każdy bok 21 ze 132. Punkt odniesienia jest częściowy i przybliżony.']):
        t(57,1044+31*j,line,18)
    foot('Wariant wzajemny   /   pomiar rozwojowy na planszach E z S09c.3   /   szczegóły w podglądzie HTML')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
