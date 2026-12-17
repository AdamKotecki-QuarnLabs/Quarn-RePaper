"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from replay_s09h import OUT
from edges_s09a import read


def report(work,out):
    fonts()

    c=Canvas(str(out/'RePaper_S09h_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Ścinki krzyżowe DARPA')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09h      •      17.12.2026',17,True,'#9AE8CE')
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
    head(1,'Dlaczego właściwy sąsiad wypada z piątki?')
    t(38,192,'Jedna kartka  /  189 ścinków  /  39 znanych długich styków',25,True)
    for k,(n,s) in enumerate([('39 / 39','możliwe ustawienie'),('33 / 39','trafiony pion'),('9 / 39','trafienie w piątce')]):
        x=38+308*k
        box(x,226,297,138,mint)
        t(x+20,294,n,44,True,teal)
        t(x+20,336,s,20,True)
    lines(416,['Po poprawnym wyrównaniu program pominął 24 z 33 par w obu kierunkach.',
               'W 12 parach wskazał właściwy numer w co najmniej jednej piątce. W trzech',
               'z nich pomylił bok. Osiem par trafiło w obu kierunkach, jedna w jednym.'])
    t(38,557,'Co zatrzymało wyszukiwanie jako pierwsze?',26,True)
    table(590,[['Etap','Pary','Kierunki'],['Brak kandydata lub dopuszczalnego przesunięcia','0','0'],
               ['Błędne przesunięcie w pionie','6','12'],['Wygrał przeciwny obrót tego samego ścinka','1','13'],
               ['Poza piątką dla badanego boku','21','32'],['W piątce boku, poza piątką całego ścinka','2','4'],
               ['Trafienie z prawidłowym ustawieniem','9','17']],[57,735,820])
    lines(1025,['Każdą parę sprawdziliśmy z obu stron. W kolumnie par liczy się lepszy wynik.',
                'To daje 78 zależnych prób. Kandydat musiał mieć właściwy numer, bok,',
                'obrót i pion. Jeden ścinek dostaje łącznie pięć różnych numerów.',
                'Każda pomyłka może mieć kilka przyczyn. Tabela pokazuje tylko pierwszą.'])
    foot('QuarnLabs   /   RePaper v0.10.12     •     DARPA Puzzle 1     •     Punkt odniesienia S09e')
    head(2,'Co widać na skanie?')
    photo(Image.open(out/'RePaper_S09h_DARPA.png'),25,148,940,633)
    t(38,814,'90 i 172    /    zaledwie 0,7 piksela różnicy',24,True)
    lines(856,['Program przesunął drugi ścinek o 185 px. Ilustracja sugeruje około 186 px.',
               'Mimo to po obu stronach wyżej ocenił co najmniej 68 innych numerów.',
               'W parze 75 i 121 pismo widać dalej od krawędzi. W pasie pomiarowym',
               'przy styku nie wykryliśmy ciemnych śladów. Liniatura pozostaje widoczna.'])
    t(38,1013,'16 i 108    /    dwa ustawienia tej samej pary',24,True)
    lines(1057,['Pierwszy wybór to −225 px, drugi −23 px. Odniesienie wynosi około −10 px.',
                'W 4 z 6 pomyłek drugi wariant mieści się w tolerancji. To nie daje czterech',
                'dodatkowych trafień. Trzeba jeszcze wybrać ten wariant i właściwy numer.'])
    foot('Widoczna przerwa wynika też z masek i sposobu zestawienia. Nie dowodzi ubytku papieru.')
    head(3,'Co decyduje o kolejności kandydatów?')
    lines(184,['W dodatkowej kontroli utrzymaliśmy wszystkie przesunięcia i miejsca dla',
               'krótkich boków. Zmienialiśmy wyłącznie sposób punktowania długich boków.',
               'W tabeli liczymy kierunki z prawidłowym ustawieniem na 78 sprawdzonych.'])
    labels=['S09e','Ocena z jednej strony','Samo pismo','Bez pisma','Sama liniatura','Bez liniatury','Sam obrys','Bez obrysu']
    data=read(OUT/'signals.csv')
    table(282,[['Składniki oceny','Na boku','W piątce','Zysk','Strata']]+
          [[s]+[v[k] for k in ('side','hit','gain','loss')] for s,v in zip(labels,data,strict=True)],[57,430,597,747,846])
    lines(811,['Po usunięciu pisma odzyskaliśmy sześć trafień, tracąc sześć innych.',
               'Bez liniatury zachowało się tylko jedno trafienie. Nie wiadomo, jak metoda',
               'zadziała na gładkim papierze. Każdy wariant korzystał z pionu wybranego',
               'wcześniej przy użyciu wszystkich trzech sygnałów.'])
    t(38,968,'Jak mocny jest ten wynik?',25,True)
    lines(1009,['Ślad po obu stronach wykryliśmy w 33 parach, z czego trafiliśmy 6. Poniżej',
               'progu na obu bokach trafiliśmy 3 z 6. Próg to 5 wierszy z ciemnymi pikselami.',
               'Odniesienie pochodzi z ilustracji złożenia i obejmuje głównie czytelne ścinki.',
               'Tolerancja ±6 px ilustracji to około ±29 px skanu. Przy ±3 px wynik spada',
               'z 17 do 13 trafień. Nie potwierdza to dokładności odtworzenia liter.'],18.5)
    foot('S09i   /   Sprawdzimy zgodność kierunku kresek i obrysu przy styku. W użyciu pozostaje S09e.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
