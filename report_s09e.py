"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from context_s09e import OUT
from edges_s09a import read


def report(work,out):
    fonts()

    c=Canvas(str(out/'RePaper_S09e_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Sąsiedzi na krótkich bokach')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09e      •      17.12.2026',17,True,'#9AE8CE')
        t(875,43,'0'+str(no)+'  /  03',17,True,white)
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
    head(1,'Czy znajdziemy sąsiada w piątce?')
    t(38,192,'DARPA Puzzle 1   /   jedna kartka, 189 fizycznych ścinków',26,True)
    lines(246,['Program zna dłuższą oś ścinka. Sam wybiera zwrot, bok i sąsiada. Przed oceną','zapisał po pięć propozycji na cały ścinek. Współrzędne z ilustracji służą ocenie.'])
    for k,(a,b) in enumerate([('25 z 61','ścinków z trafieniem'),('16 z 66','różnych styków'),('28 ze 132','kierunków')]):
        x=38+308*k
        box(x,326,297,133,mint)
        t(x+15,384,a,36,True,teal);t(x+15,429,b,19,True)
    t(38,524,'Co dała każda zmiana?',26,True)
    data=read(OUT/'metrics.csv')
    def score(mode,group,k='rank',field='five'):
        return next(r[field] for r in data if r['mode']==mode and r['group']==group and r['limit']==k)
    modes=[('base','S09d'),('fixed','Cztery ścinki'),('guard','Z ochroną długich boków'),
           ('color','Pomiar papieru bez czwórek'),('combined','Pomiar papieru i czwórki')]
    table(560,[['Metoda','Krótki bok','Długi bok','Łącznie','Styki']]+[
        [label,score(m,'Y')+'/54',score(m,'X')+'/78',score(m,'XY')+'/132',score(m,'XY',field='distinct')+'/66'] for m,label in modes],[53,418,571,723,858])
    lines(942,['Największą zmianę dał nowy pomiar krawędzi i odstępu między liniami kartki.','Uwzględnienie bocznych sąsiadów podniosło wynik z 8 do 11 na krótkich bokach.','Zachowaliśmy wszystkie dotychczasowe trafienia na długich bokach.'])
    box(38,1052,914,136,'#FFF1E4')
    t(53,1091,'Co naprawdę wiemy?',21,True,'#963F23')
    for j,s in enumerate(['Ilustracja daje 64 przybliżone pozycje. Tylko 61 ma choć jeden znany styk.', 'Nie znamy odsetka poprawnych propozycji w całym zbiorze.']):
        t(53,1130+31*j,s,18)
    foot('RePaper   /   S09e      •      Wynik rozwojowy na jednej kartce w linie. Każdy styk badamy z obu stron.')
    head(2,'Jak wyglądają znalezione pary?')
    photo(Image.open(out/'RePaper_S09e_DARPA.png'),38,167,914,525)
    t(38,749,'Para 111 i 131',25,True)
    lines(801,['Każdy z tych ścinków wskazał drugi na pierwszym miejscu. Na siedem znanych','par pokazanych powyżej cztery zostały znalezione w obu kierunkach. Pozostałe','trzy wskazał tylko jeden z dwóch ścinków.'])
    t(38,951,'Dlaczego wciąż potrzebujemy weryfikacji?',25,True)
    lines(1001,['W przypadku 79 i 22 program poprawnie wskazał sąsiada, ale do oceny użył','także bocznych ścinków 165 i 155. Ilustracja nie potwierdza tej czwórki.','Żaden pełny układ, który wsparł pokazane trafienia, nie ma potwierdzenia','w niepełnym kluczu. Samego wskazania nie traktujemy jako dowodu połączenia.'])
    foot('RePaper   /   S09e      •      Wyświetlamy końce ścinków bez uzupełniania brakującego pisma.')
    head(3,'Jak wrażliwy jest wynik na linie papieru?')
    t(38,190,'Odstęp zmierzony z obrazów wyniósł 123 piksele',25,True)
    lines(242,['Zmierzyliśmy odstęp ponownie na 100 losowych podzbiorach po 94 ścinki.','Dla każdego uzyskanego odstępu oceniliśmy te same 54 kierunki na całym skanie.'])
    table(320,[['Odstęp w px','Podzbiory','5 na ścinek','5 na bok']]+[
        [r['pitch'].replace('.',','),r['halves'],r['Y_rank']+'/54',r['Y_side_rank']+'/54'] for r in read(OUT/'sensitivity.csv')],[58,306,538,766])
    lines(803,['Wyniki 5–13 na 54 dotyczą tego samego dokumentu. Dopóki nie sprawdzimy','metody na kolejnych kartkach, nie wiemy, na ile wynik się powtórzy.'])
    t(38,910,'Co dało przetasowanie bocznych sąsiadów?',23,True)
    lines(955,['W 100 kontrolach wynik na krótkich bokach wyniósł od 5 do 10 trafień.','Przy zmierzonym układzie było ich 11. Wariant łączony wybrano po obejrzeniu','pierwszych wyników. Kontrola pomaga zrozumieć efekt, ale wymaga powtórzenia.'])
    box(38,1063,914,120,mint)
    t(52,1105,'Większy limit   /   do 20 propozycji na ścinek',21,True,teal)
    t(52,1150,'Pięć miejsc na każdy bok pozwoliło odnaleźć 24 z 66 znanych styków.',19)
    foot('RePaper   /   S09e      •      Następny test obejmie niepewność odstępu linii i papier bez liniatury.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
