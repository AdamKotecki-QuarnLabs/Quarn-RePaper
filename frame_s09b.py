"""Print at actual size, duplex on the long edge. Numbers 0:7 on A, 8:15 on B."""
from tray_s09b import W,H,SIDE,CENTERS,DICT,cv,Path
import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
def fonts():
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))

def generate(path):
    fonts()
    c=Canvas(str(path),pagesize=(W*mm,H*mm))
    c.setTitle('RePaper • S09b • Ramka A4 do zdjęć z obu stron')
    for base,face in [(0,'A'),(8,'B')]:
        c.setFillColorRGB(0,0,0)
        def txt(x,y,s,n=9,font='R'):
            c.setFont(font,n)
            c.drawCentredString(x*mm,(H-y)*mm,s)
        for k,(x,y) in enumerate(CENTERS):
            rows=cv.aruco.generateImageMarker(DICT,k+base,7)
            for i,row in enumerate(rows):
                for j,v in enumerate(row):
                    if v==0:
                        c.rect((x-7+2*j)*mm,(H-y+5-2*i)*mm,2*mm+.008,2*mm+.008,fill=1,stroke=0)
        txt(58,13,'REPAPER    /    S09b',12,'B')
        txt(58,19,'RAMKA  A4     •     1 : 1',8)
        txt(152,16,'STRONA  '+face,17,'B')
        c.setLineWidth(.3)
        for x in [22,188]:
            for y in [25,272]:
                c.line((x-1.6)*mm,(H-y)*mm,(x+1.6)*mm,(H-y)*mm)
                c.line(x*mm,(H-y-1.6)*mm,x*mm,(H-y+1.6)*mm)
                c.circle(x*mm,(H-y)*mm,.9*mm)
        c.setDash(4,2)
        c.rect(25*mm,30*mm,160*mm,237*mm)
        c.setDash()
        c.setFillColorRGB(.32,.39,.45)
        txt(105,125,'Wytnij to okno po wydrukowaniu obu stron',14,'B')
        txt(105,136,'160 × 237 mm   •   linia przerywana',12)
        txt(105,155,'Druk dwustronny 100%   /   obrót po długiej krawędzi',10)
        txt(105,164,'Sprawdź pod światło, czy cztery krzyżyki pokrywają się.',10)
        txt(105,173,'Ułóż ścinki pojedynczo, minimum 5 mm od brzegu okna.',10)
        txt(105,182,'Zostaw przerwy między ścinkami i zachowaj wszystkie znaczniki w kadrze.',10)
        c.setFillColorRGB(0,0,0)
        c.line(55*mm,23*mm,155*mm,23*mm)
        for i in range(11):
            x=(55+i*10)*mm
            c.line(x,23*mm,x,(23+(2 if i in (0,10) else 1))*mm)
        txt(58,284,'ODCINEK KONTROLNY   100 mm',9,'B')
        txt(152,284,'ODWRÓĆ WOKÓŁ DŁUGIEJ OSI',9,'B')
        c.showPage()
    c.save()

if __name__=='__main__':
    generate(Path(sys.argv[1]))
