"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from rank_s09i import OUT
from edges_s09a import read


def report(work,out):
    fonts()

    c=Canvas(str(out/'RePaper_S09i_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Obrys a wybór sąsiada')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09i      •      17.12.2026',17,True,'#9AE8CE')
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
    head(1,'Kształt krawędzi pomaga znaleźć sąsiada')
    t(38,190,'DARPA Puzzle 1   /   189 fizycznych ścinków z jednej kartki',24,True)
    box(38,230,914,154,mint)
    t(62,299,'9 → 13',50,True,teal)
    t(301,284,'znanych par wśród pięciu propozycji',25,True)
    t(301,331,'23,1% → 33,3% z 39 długich styków',22,False,grey)
    lines(435,['Program zachował wszystkie dziewięć wcześniej znalezionych par i dodał',
               'cztery. Podniesienie wagi obrysu wystarczyło do znalezienia tych samych',
               'czterech par. Pomiar nachylenia kresek nie zwiększył ich liczby.'])
    t(38,575,'Co znalazło się w pierwszej piątce?',26,True)
    table(610,[['Jak liczymy trafienia','S09e','S09i'],
               ['Właściwy numer w co najmniej jednym kierunku','12 / 39','17 / 39'],
               ['Właściwy numer i ustawienie w co najmniej jednym','9 / 39','13 / 39'],
               ['Właściwe ustawienie w obu kierunkach','8 / 39','10 / 39'],
               ['Trafienia liczone osobno dla obu kierunków','17 / 78','23 / 78'],
               ['Ścinki ze znalezionym sąsiadem na dowolnym boku','25 / 61','27 / 61']],[55,720,848])
    lines(990,['Jedna para daje dwie zależne próby wyszukiwania. Ścinek A może wskazać B,',
               'nawet jeśli B nie wskaże A. Trafienie wymaga zgodności numeru, boku,',
               'obrotu i pionu. Ostatni wiersz obejmuje również krótkie boki. W kluczu',
               '61 ścinków ma co najmniej jednego znanego sąsiada.'],19)
    foot('QuarnLabs   /   RePaper v0.10.13    •    Pomiar rozwojowy na jednej kartce w linie')
    head(2,'Te same przesunięcia, inna kolejność')
    photo(Image.open(out/'RePaper_S09i_DARPA.png'),22,148,946,650)
    t(38,829,'Jak czytać pozycje pod wycinkami?',24,True)
    lines(871,['Dla ścinka 160 kandydat 119 awansował z ósmego miejsca na pierwsze.',
               'W drugą stronę para awansowała z dziesiątego miejsca na pierwsze.',
               'Oba wskazania zmieściły się w końcowych piątkach. Pozycja na jednym',
               'boku nie gwarantuje miejsca w pięciu propozycjach na cały ścinek.'])
    t(38,1034,'Gdzie jeszcze się mylimy?',24,True)
    lines(1074,['90 i 172 przesunęły się z miejsc 69 i 70 na 28 i 35. Nadal są za daleko.',
                'Wypadło też jedno wskazanie z 25 do 153. Odwrotne wskazanie pozostało.',
                'Łącznie przybyło siedem trafnych wskazań, a ubyło jedno.'])
    foot('Zdjęcia pokazują zestawione fragmenty skanu. Szerokość szczeliny zależy również od masek.')
    head(3,'Co odpowiada za zmianę wyniku?')
    lines(184,['Dla 124 608 dopuszczonych ustawień pozostawiliśmy wcześniejszy pion.',
               'Program mierzył zgodność obrysu w dwóch skalach i badał dziewięć nachyleń',
               'kresek w pasie do 13 pikseli od styku. Wyniki porównaliśmy po zapisie list.'])
    table(287,[['Wariant','Kierunki','Pary','Obustronnie'],
                ['Dotychczasowa ocena S09e','17','9','8'],
                ['Dodany kierunek kresek','18','9','9'],
                ['Dodany lokalny obrys','23','13','10'],
                ['S09i z oboma dodatkami','23','13','10'],
                ['S09i bez liniatury przy ocenie','10','5','5'],
                ['Większa waga dawnego obrysu¹','22','13','9']],[56,540,675,794])
    lines(709,['¹ Dodatkowa kontrola po ocenie. Po przesunięciu nowego profilu krawędzi',
               'o 10 px w jedną lub drugą stronę wynik obrysu spadł z 23 do 14 trafień.',
               'Przy 40 px pozostało 8 lub 9. Po wyłączeniu liniatury wciąż korzystaliśmy',
               'z wcześniej wybranego pionu. Wynik nie opisuje papieru bez linii.'],18.5)
    t(38,881,'Granice wniosku i następny krok',25,True)
    lines(924,['Długą oś ścinków wyprostowaliśmy przed testem. Program sam wybierał',
               'zwrot 0° lub 180°, sąsiada i bok. Odniesienie to przybliżony układ',
               'z ilustracji złożenia, obejmujący głównie czytelne ścinki. Dopuszczamy',
               'około 29 px odchylenia na skanie. Przy dwukrotnie mniejszej tolerancji',
               'S09i zachowuje 19 trafień wobec 13 w S09e. W S09j sprawdzimy, czy obrys',
               'pomoże wybrać również przesunięcie bez użycia pomiaru liniatury.'],18.5)
    foot('Niezależna weryfikacja wymaga kolejnych fizycznie zniszczonych stron z oryginałami.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
