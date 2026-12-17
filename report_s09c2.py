"""Generate the evidence report from three crosscut trials."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts
from maps_s09c2 import COLORS
from score_s09c2 import OUT,read

def report(work,sheets,out):
    fonts()
    results=json.loads((OUT/'results.json').read_text())
    c=Canvas(str(out/'RePaper_S09c2_Astra.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  GPT-6.3 Astra i ścinki krzyżowe')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09c.2      •      17.12.2026',17,True,'#9AE8CE')
        t(875,43,'0'+str(no)+'  /  04',17,True,white)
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
    s=results['sorting'];a=s['all'];b=results['b']['XY'];c0=results['c']['XY']
    q=json.loads((OUT/'control.json').read_text())
    head(1,'Czy da się rozdzielić zawartość kosza?')
    t(38,181,'Trzy prawdziwe skany, symulowane cięcie 4 × 38 mm, 1231 wymieszanych ścinków.',21,True)
    lines(225,['GPT-6.3 Astra poprawnie wskazał trzy strony i podzielił ścinki według wyglądu druku.',
               'Nie dostał oryginałów ani liczby stron. W kolejnym kroku widział tylko własne grupy.'])
    box(38,299,914,138,mint)
    for k,(number,label) in enumerate([(a['correct'],'prawidłowo'),(a['wrong'],'błędnie'),(a['refused'],'bez decyzji')]):
        x=61+297*k
        t(x,366,str(number),40,True,teal if k!=1 else '#A73420')
        t(x,406,label,20,True)
    t(38,502,'Wynik sortowania',25,True)
    rows=[['Ścinki','Ogółem','Przypisane','Dobre','Trafność¹','Z całości²']]
    for name,k in [('Wszystkie','all'),('Wyraźny druk','printed'),('Mało druku','faint')]:
        v=s[k];rows.append([name,v['total'],v['assigned'],v['correct'],pct(v['accuracy']),pct(v['yield_correct'])])
    table(532,rows,[53,261,383,546,657,804])
    lines(794,['¹ Odsetek poprawnych wśród przypisanych.     ² Odsetek poprawnych w całej danej grupie.',
               'Wyraźny druk oznacza co najmniej 100 pikseli ciemniejszych niż 150 w skali 0–255.'],17)
    t(38,913,'Co widać na planszy wejściowej?',23,True)
    photo(Image.open(sheets/'puzzle_c/01.png').crop((0,0,1500,363)),39,943,912,222)
    foot('Fragment planszy C    •    losowa numeracja    •    dłuższa oś pionowo    •    obrót o 0° lub 180°')
    head(2,'Które ścinki trafiły na właściwą stronę?')
    lines(185,['Poniżej wynik sortowania nałożony na prawidłowe położenia z klucza. Model odpowiadał',
               'tylko za wybór grupy. Mapy nie przedstawiają samodzielnie odtworzonych stron.'])
    for k,(name,doc) in enumerate(zip(['Regulamin','Biuletyn YFU','List do rodziców'],s['docs'])):
        x=38+309*k
        t(x,290,doc+'   /   '+name,18,True)
        photo(Image.open(work/(doc+'.png')),x,314,294,385)
    for k,(tag,label) in enumerate([('correct','Trafienie'),('wrong','Błąd'),('abstain','Bez decyzji'),('missing','Brak w koszu')]):
        x=38+228*k
        box(x,736,24,24,COLORS[tag]);t(x+32,756,label,17,True)
    rows=[['Strona','Ścinki','Trafienia','Błędy','Bez decyzji','Z całości']]
    for doc,v in s['by_doc'].items():
        rows.append([doc,v['total'],v['correct'],v['wrong'],v['refused'],pct(v['yield_correct'])])
    table(806,rows,[53,202,329,498,619,800])
    lines(1084,['Wirtualna niszczarka pocięła stos trzech stron według wspólnej mapy. Z 1296 ścinków',
                 'usunięto losowo 65. W rzeczywistym zastosowaniu dochodzą błędy wycinania obrysów',
                 'ze zdjęcia, przesłonięcia papieru i rozpoznawanie obu stron.'])
    foot('Kolory opisują decyzję dla pojedynczego ścinka    •    źródło układu i mapy położeń to symulator S09')
    head(3,'Jedna kartka • skąd się wzięło dodatkowe R?')
    t(38,180,'D002 po symulowanym cięciu w kratkę. Brakuje 27 z 432 fragmentów.',22,True)
    lines(225,['W poprzedniej próbie agent ułożył wszystkie 28 fizycznych pasków D002. Tutaj odczytał',
               'datę i część nagłówka. Podał „YFUR” z zastrzeżeniem. Na oryginale widnieje „YFU”.'])
    photo(Image.open(work/'hole.png'),39,312,455,485)
    t(527,353,'Jeden ścinek, trzy pomyłki',23,True)
    for k,(color,label) in enumerate([('#ffc55d','Brakujący fragment'),('#e88980','Położenie ścinka 43')]):
        box(528,394+k*45,24,24,color);t(567,414+k*45,label,19,True)
    for i,line in enumerate(['Model umieścił ścinek 43 między','358 i 213 oraz nad 353. W oryginale','jest on dalej na prawo, przy końcu','słowa PRESENTER. Zawiera część R.',
                              'Jedyny fragment pasujący do tych','trzech sąsiadów usunęliśmy losowo','przed próbą. Połączenia sugerują,','skąd mógł się wziąć błąd w tytule.']):
        t(527,519+i*31+(i>=4)*13,line,19)
    t(38,856,'32 z 35 wskazanych styków były poprawne. To 3,11% dostępnych styków.',21,True)
    table(890,[['Kierunek','Trafione','Wskazane','W kluczu','Pokrycie'],
               ['Lewo → prawo',29,31,699,'4,15%'],['Góra → dół',3,4,329,'0,91%']],[52,304,465,648,800])
    lines(1106,['Model poprawnie obrócił wszystkie 33 użyte ścinki. Największa połączona grupa',
                'prawidłowych wskazań zawiera 17 elementów. Agent nie odtworzył całej strony.'])
    foot('Położenia na skanie D002 pokazano według klucza. Model nie otrzymał skanu ani oznaczeń.')
    head(4,'Od sortowania do rekonstrukcji')
    t(38,188,'Najpierw podział na strony, potem łączenie wewnątrz grup',23,True)
    lines(233,['Agent wskazał trzy strony. Wśród 796 ścinków, które przypisał zarówno agent, jak',
                'i algorytm porównujący wygląd druku, Astra trafiła 783 razy, algorytm 458 razy.',
                'Algorytm z góry znał liczbę stron. Na wszystkich trzech stronach różnił się krój pisma.'])
    box(38,346,914,184,mint)
    t(56,389,'1214 z 3175 styków stało się niedostępnych po sortowaniu',22,True,teal)
    t(56,428,'Do składania wróciły wyłącznie grupy zaproponowane przez agenta. Nie poprawialiśmy',18)
    t(56,462,'ich ani nie dodawaliśmy odrzuconych ścinków. W grupach zostało 1961 możliwych styków.',18)
    t(56,496,f"Model trafił {c0['oriented']} z {c0['proposed']} razy. To 1,45% z 3175 styków. Nie złożył całej strony.",19,True,teal)
    t(38,601,'Osobna próba na fizycznych ścinkach DARPA',24,True)
    photo(Image.open(sheets/'puzzle_a/01.png').crop((0,0,1776,530)),38,630,914,275)
    lines(945,['Z 189 obiektów agent wykorzystał 19 i podał 21 par. Dla czterech par znamy',
               'przybliżone pozycje obu ścinków. Jedna para występuje w wykazie znanych styków.',
               'Pozostałych 17 par nie da się ocenić na podstawie tego materiału.'])
    lines(1091,['Agent odczytał m.in. „HUNT” i zasugerował „GOOD LUCK”. Rozpoznał podobieństwo',
                'do zagadki DARPA. Brakuje pełnej rekonstrukcji oraz skanu oryginału do porównania.'])
    foot('Trzy osobne konteksty GPT-6.3 Astra    •    tylko wgląd w plansze zgodnie z poleceniem    •    próba rozwojowa')
    c.save()

if __name__=='__main__':report(*map(Path,sys.argv[1:]))
