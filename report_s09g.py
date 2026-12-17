"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from rank_s09g import OUT
from edges_s09a import read


def report(work,out):
    fonts()

    c=Canvas(str(out/'RePaper_S09g_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Wyrównanie wierszy i ciągłość druku')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09g      •      17.12.2026',17,True,'#9AE8CE')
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
    head(1,'Pasek może pasować o wiersz za wysoko')
    t(38,192,'UnShredder   /   30 pasków z jednej drukowanej strony',25,True)
    lines(244,['W S09f trzy razy trafiliśmy w numer, bok i zwrot paska. Za każdym razem', 'przesunięcie było błędne o 30 lub 62 piksele. Wiersze druku są od siebie', 'oddalone o około 31,5 piksela. Teraz sprawdzamy też położenie w pionie.'])
    for k,(a,b) in enumerate([('18 z 18','par wyrównanych'),('12 z 18','par w piątce'),('6 z 18','par w obie strony')]):
        x=38+308*k
        box(x,357,297,128,mint)
        t(x+15,412,a,36,True,teal);t(x+15,458,b,19,True)
    t(38,543,'Która zmiana pomogła?',24,True)
    table(575,[['Wyrównanie','Ocena','Pion¹','W piątce','Oba²'],
               ['Brzeg paska','Prosta','8/36','3/36','0/36'],
               ['Brzeg paska','Sieć S09b','8/36','5/36','4/36'],
               ['Wiersze tekstu','Prosta','36/36','0/36','0/36'],
               ['Wiersze tekstu','Sieć S09b','36/36','18/36','18/36']],[53,314,525,663,840])
    lines(889,['¹ Sprawdzamy wysokość właściwej pary także wtedy, gdy wypada poza piątkę.', '² Prawidłowy numer, bok, zwrot i pion z tolerancją 3 px. Każdy styk oceniamy', '    w obu kierunkach. Pula to 29 innych pasków w dwóch zwrotach.'],18)
    box(38,1007,914,169,'#FFF1E4')
    t(54,1051,'Co pozostaje do rozwiązania?',21,True,'#963F23')
    for j,s in enumerate(['W połowie kierunków właściwy sąsiad nadal wypada poza piątkę pomimo', 'dobrego wyrównania. Sieć ocenia zgodność fragmentów druku. Nie czyta', 'tekstu i nie domalowuje znaków.']):
        t(54,1090+31*j,s,18)
    foot('RePaper   /   S09g      •      Położenia odniesienia oszacowaliśmy z obrazu strony w S09f. To próba rozwojowa.')
    head(2,'Ten sam fragment przed korektą i po niej')
    photo(Image.open(out/'RePaper_S09g_paski.png'),38,157,914,638)
    t(38,849,'Jak czytać przykłady?',25,True)
    lines(901,['Dla pary 19 i 24 błąd spadł z 31,5 do 0,5 px. Pasek 24 wskazał 19 jako pierwszy.', 'W przeciwnym kierunku właściwy pasek był czwarty na swoim boku i wypadł', 'poza pięć miejsc wspólnych dla obu boków.'],18)
    lines(1034,['W parze 26 i 14 algorytm skorygował przesunięcie o 30 px, ale sieć nie wybrała', 'sąsiada w żadną stronę. Na ilustracji pion pochodzi z porównania pasków.', 'Wzorzec posłużył do oceny i wyboru pokazanego wycinka po zapisaniu list.'],18)
    foot('RePaper   /   S09g      •      Razvan Ranca, UnShredder, p01_Shreds.png i p01.png. Skala wzorca skorygowana.')
    head(3,'Co się dzieje na krótszej krawędzi?')
    t(38,190,'Drukowane paski   /   mniej informacji dla sieci',25,True)
    lines(237,['Zachowaliśmy wyrównanie z całych pasków. Sieć oceniała coraz dłuższe odcinki.', 'Poniżej średnia liczba trafień w piątce ze wszystkich możliwych początków.'],18)
    data=read(OUT/'length_summary.csv')
    for j,r in enumerate(data):
        y=316+59*j
        t(45,y+25,r['span']+' px',19,True)
        box(171,y,572,32,'#ECF2F4')
        box(171,y,572*float(r['mean'])/20,32,teal)
        t(769,y+24,('%.2f'%float(r['mean'])).replace('.',',')+' / 36',20,True)
    lines(642,['To kontrola ilości tekstu na paskach. Przy najdłuższym odcinku możliwe było', 'jedno ustawienie. Przy pozostałych położenia częściowo się pokrywały.'],18)
    t(38,744,'DARPA   /   189 fizycznych ścinków kratkowych',25,True)
    table(778,[['Metoda na długim boku','Długi bok','Krótki bok','Razem'],
               ['S09e','17/78','11/54','28/132'],['Sieć S09b','2/78','11/54','13/132'],
               ['Połączenie ocen','7/78','11/54','18/132']],[53,440,612,789])
    lines(1046,['Pozostaje S09e. Krótkie boki i przesunięcia były identyczne we wszystkich', 'wariantach. Na tej kartce z pismem ręcznym sieć wyuczona na druku zawiodła.', 'Nie można przypisać różnicy wyłącznie długości krawędzi.'],18)
    foot('RePaper   /   S09g      •      Jedna kartka DARPA, niepełny klucz z ilustracji. Weryfikacja pozostaje ręczna.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
