"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from smooth_s09f import OUT
from edges_s09a import read


def report(work,out):
    fonts()

    c=Canvas(str(out/'RePaper_S09f_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Wpływ liniatury na wybór sąsiada')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09f      •      17.12.2026',17,True,'#9AE8CE')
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
    head(1,'Czy uśrednianie poprawia wybór?')
    t(38,192,'Zostaje dotychczasowa metoda z S09e',28,True,teal)
    lines(247,['Dla 189 ścinków fizycznej kartki DARPA obie metody wskazały te same znane', 'styki w piątce. Przy mniej dokładnym pomiarze linii uśrednianie zmieniało listy', 'rzadziej, ale nie poprawiło średniej liczby trafień.'])
    for k,(a,b) in enumerate([('25 z 61','ścinków z trafieniem'),('16 z 66','różnych styków'),('28 ze 132','kierunków')]):
        x=38+308*k
        box(x,362,297,128,mint)
        t(x+15,417,a,36,True,teal);t(x+15,464,b,19,True)
    t(38,551,'100 pomiarów odstępu na podzbiorach po 94 ścinki',24,True)
    labels=['Jeden odstęp','Siedem odstępów','Linie blisko cięcia','Blisko cięcia i średnia']
    data=read(OUT/'summary.csv')
    pl=lambda x:str(x).replace('.',',')
    table(590,[['Pomiar','Zgodność list','Średnia / 54','Zakres','5 na bok¹']]+[
        [label,pl(round(float(r['retention_pct']),2))+'%',pl(r['short_mean']),r['short_min']+'–'+r['short_max'],pl(r['side_mean'])]
        for label,r in zip(labels,data)],[53,328,508,686,819])
    lines(906,['Zgodność to odsetek zachowanych propozycji na krótkich bokach w porównaniu', 'z tą samą metodą przy pomiarze na całym skanie. Liczymy numer, bok i obrót.', 'Średnia podaje liczbę znanych kierunków na krótkich bokach w jednej piątce.'],18)
    box(38,1022,914,160,'#FFF1E4')
    t(54,1064,'¹ Większy budżet zmienia wynik',21,True,'#963F23')
    for j,s in enumerate(['Przy pięciu propozycjach na każdy bok średnia rośnie z 20,91 do 21,91 na 54.', 'To do 20 propozycji na ścinek. Główna próba dopuszcza łącznie tylko pięć.']):
        t(54,1107+33*j,s,18)
    foot('RePaper   /   S09f      •      Podzbiory pochodzą z jednego skanu. Wszystkie 189 ścinków pozostaje w puli.')
    head(2,'Ile informacji dają linie kartki?')
    t(38,190,'Ta sama kartka, kolejne wyłączane pomiary',26,True)
    lines(245,['W zwykłym przebiegu mierzymy odstęp linii na krótkich końcach i zgodność', 'linii przy długich krawędziach. Obydwa sygnały można wyłączyć w programie.'])
    table(324,[['Wariant','Krótki bok','Długi bok','Razem','Styki'],
        ['S09e oraz średnia','11/54','17/78','28/132','16/66'],
        ['Bez okresu na końcach¹','6/54','17/78','23/132','13/66'],
        ['Nowy podział miejsc²','7/54','17/78','24/132','14/66'],
        ['Bez obu pomiarów','7/54','1/78','8/132','5/66']],[53,406,565,718,855])
    lines(648,['¹ Zachowano pierwotne miejsca zarezerwowane dla długich boków.', '² Miejsca przydzielono od początku, bez pomiaru okresu na krótkich bokach.'],18)
    t(38,765,'Największa strata występuje na długim boku',25,True)
    lines(820,['Po wyłączeniu dopasowania linii na długich bokach zostaje 1 z 17 trafień', 'liczonych według kierunku. Nawet przy pięciu propozycjach na każdy bok', 'liczba trafień długich spada z 21 do 8.'])
    box(38,942,914,220,mint)
    t(54,989,'Granice wniosku',22,True,teal)
    for j,s in enumerate(['Linie wciąż są na skanie i mogą wpływać na pomiar koloru oraz pisma.', 'Klucz pochodzi z ilustracji i obejmuje jedynie część styków. Nie znamy', 'odsetka prawdziwych par wśród wszystkich propozycji. Brakuje niezależnej', 'próby na papierze bez liniatury zniszczonym niszczarką krzyżową.']):
        t(54,1034+j*31,s,18)
    foot('RePaper   /   S09f      •      DARPA Puzzle 1. Dwie strony tego samego styku są zależne.')
    head(3,'Osobny test na paskach z drukiem')
    photo(Image.open(out/'RePaper_S09f_paski.png'),38,158,914,608)
    t(38,821,'3 trafienia w 36 kierunkach',26,True)
    lines(871,['Archiwum UnShredder zawiera 30 pasków i obraz strony „Vorwort”. Dopiero', 'po zapisaniu propozycji porównaliśmy wnętrza pasków ze wzorcem. Po korekcie', 'skali i skosu 23 paski dały spójne położenia. Sprawdziliśmy 18 par w obie strony.'],18)
    lines(1009,['Prosta miara ciągłości czarnego druku znalazła dwie różne pary. Raz wskazała', 'sąsiada na pierwszym miejscu. Położenia oszacowaliśmy sami. Ten pilotaż ma', 'inny kształt ścinków, inny algorytm i osobny klucz.'],18)
    t(38,1164,'Źródło    Razvan Ranca, UnShredder, code/SampleDocs, wersja 6bbcc39.',17,False,grey)
    foot('RePaper   /   S09f      •      Bez uzupełniania treści. Połączenia wymagają sprawdzenia na skanie.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
