"""Report on physical paper only. All displayed pixels from original scans."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from prepare_s09d import OUT,read


def report(work,out):
    fonts()
    results={r['mode']:r for r in read(OUT/'metrics.csv')}
    c=Canvas(str(out/'RePaper_S09d_wyniki.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Wyrównanie na prawdziwych ścinkach')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09d      •      17.12.2026',17,True,'#9AE8CE')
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
    def pct(q):
        return ('%.1f'%(100*q)).replace('.',',')+'%' if q!=None else '—'
    head(1,'Które ścinki rzeczywiście do siebie pasują?')
    t(38,180,'DARPA Puzzle 1   /   189 fizycznych ścinków krzyżowych',24,True)
    lines(222,['Na każdym ścinku szukamy pięciu sąsiadów. Znamy przybliżone pozycje tylko dla',
               'części kartki. Porównujemy 66 znanych styków w obie strony, czyli 132 kierunki.'])
    photo(Image.open(work/'chain.png'),38,298,355,630)
    t(429,328,'18 z 132',40,True,teal)
    t(429,368,'trafień przy pięciu miejscach na ścinek',20,True)
    for j,line in enumerate(['Poprzednio było ich 3. Nowa metoda szuka',
           'ciągłości pisma, linii notesu i obrysu na tym',
           'odcinku, na którym ścinki leżą obok siebie.']):
        t(429,410+31*j,line,19)
    t(429,548,'10 z 66',37,True,teal)
    t(429,586,'różnych styków znalezionych choć raz',20,True)
    for j,line in enumerate(['Po lewej pokazano cztery takie styki.',
          'Kolejność przykładu wybrano po ocenie.',
          'Przesunięcia pionowe podał algorytm.',
          'Pozostawiono obrys i tło przy krawędzi.']):
        t(429,628+31*j,line,19)
    box(413,768,539,140,mint)
    t(429,805,'Większa lista daje 29 trafień na 132.',20,True,teal)
    t(429,846,'Przy pięciu miejscach na każdy bok mamy',18)
    t(429,876,'do 20 kandydatów. Odnaleziono 16 styków.',18)
    table(951,[['Typ styku','Kierunki','5 na ścinek','5 na bok'],['Długi bok','78','17','21'],['Krótki bok','54','1','8']],[55,366,554,777])
    lines(1153,['Podstawą oceny jest wtórna ilustracja złożenia. Brak pełnego oryginału wyklucza obliczenie',
              'odsetka poprawnych propozycji wśród wszystkich połączeń wskazanych przez algorytm.'],17,28)
    foot('RePaper   /   S09d    •    Numer, bok i obrót muszą się zgadzać. Próba dotyczy jednej fizycznej kartki.')
    head(2,'Ile daje niezależne wyrównanie pasków?')
    t(38,182,'DeepRec D3   /   1045 wybranych styków z 86 fizycznie zniszczonych stron',22,True)
    lines(222,['Każdy lewy pasek porównano z 14–27 innymi paskami jego strony. Program znał ich',
               'zwrot. W nowej próbie wyliczył pion osobno dla każdej pary bez kolejności pasków.'])
    box(38,301,914,124,mint)
    for i,(v,s) in enumerate([('91,2%','trafień na pierwszym miejscu'),('98,3%','trafień w piątce'),('+25,7 p.p.','zysk z dłuższego odcinka')]):
        x=55+304*i;t(x,360,v,36,True,teal);t(x,399,s,17,True)
    t(38,480,'Ten sam model, różne sposoby ustawienia pasków',24,True)
    rows=[['Sposób wyrównania','Odcinek','Pierwszy','W piątce']]
    for name,key in [('Środki pasków','center5'),('Wcześniejszy układ S08i','old5'),('Lokalny obrys 25 mm','local5'),
                     ('Cały obrys pary','pair1'),('Cały obrys pary','pair5'),('Cały obrys i korekta ±3 px','pair_search')]:
        u=results[key];rows.append([name,'5 mm' if key=='pair1' else '25 mm',u['first'],u['top5']])
    table(515,rows,[55,474,624,803])
    lines(935,['Przy wyrównaniu z całego obrysu wydłużenie odcinka druku z 5 do 25 mm dało',
               '953 trafienia zamiast 684. Na 70 stronach wynik się poprawił, na 3 pogorszył.',
               'Przedział 95% dla zmiany wynosi od +22,0 do +29,4 punktu procentowego.'],19)
    lines(1077,['Po ujednoliceniu pikseli dawne ustawienie dało 929 zamiast 928. Zysk z samej zmiany',
                'wyrównania wyniósł 24 trafienia. Metoda lokalna uzyskała 828. Nie można zakładać,',
                'że krótki ścinek krzyżowy dostarczy informacji z całego długiego paska.'],18)
    foot('Pytania wybrano wcześniej z pomocą oryginałów. Zbiór D3 był używany w poprzednich próbach rozwojowych.')
    head(3,'Dlaczego wciąż trzeba sprawdzać połączenia?')
    t(38,179,'D053   /   błędne połączenie przyjęte przez model',24,True)
    lines(222,['Po pasku nr 2 algorytm wybrał pasek nr 18. Właściwy nr 3 zajął drugie miejsce.',
               'Pion dla właściwej pary różnił się od oszacowania z oryginału tylko o jeden piksel.'])
    for j,(s,d) in enumerate([('Wybór modelu','2 + 18'),('Właściwa para','2 + 3'),('Oryginał','według lewej strony'),('Oryginał','według prawej strony')]):
        x=38+j*230
        box(x,302,219,467,'#EDF2F6')
        t(x+13,338,s,20,True,teal if j else '#A03525');t(x+13,367,d,16)
        photo(Image.open(work/f'D053_{j}.png'),x+10,391,199,362)
    lines(811,['Dwa wycinki wzorca pokazują ten sam obszar. Osobne dopasowanie lewej i prawej',
              'strony różniło się o 8 pikseli w poziomie. Nie oceniamy tu poprawności pojedynczej',
              'litery. Szarość pomiędzy paskami zaznacza obszar poza papierem i separator.'],18)
    box(38,932,914,232,'#FFF1E4')
    t(56,973,'Co się dzieje, gdy brakuje właściwego sąsiada?',22,True,'#863915')
    for j,s in enumerate(['Przy kompletnym zestawie algorytm przyjął 512 z 1045 propozycji. Wśród nich',
              '511 było prawidłowych. W osobnej kontroli po ukryciu właściwych pasków przyjął',
              '12 fałszywych połączeń na 1045 prób (1,15%). Cel wynosił najwyżej 1%.',
              'Nie włączamy automatycznego zatwierdzania.']):
        t(56,1018+34*j,s,18,j==3)
    foot('D053    •    Tożsamość sąsiada potwierdzają numeracja i audyt nadruku. Bez generowania brakującego tekstu.')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
