"""Generate the station diagram, capture procedure and empirical results."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts
import sys
from audit_s09c import panels
from profiles_s09c import OUT,read
def build(source,raw,folder,out):
    fonts()
    c=Canvas(str(out/'RePaper_S09c.pdf'),pagesize=(990,1100))
    c.setTitle('RePaper • S09c • Wybór sąsiada i kontrola pomyłek')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF';rust='#A54224'
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1100-y-h,w,h,fill=1,stroke=0)
    def line(x,y,x1,y1,color,w=2):
        c.setLineWidth(w);c.setStrokeColor(HexColor(color));c.line(x,1100-y,x1,1100-y1)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<966,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1100-y,s)
    def heading(no,title,sub):
        rect(0,0,990,132,navy)
        t(38,42,'REPAPER     /     S09c      •      17.12.2026',17,True,'#9AE8CE')
        t(875,42,no+'  /  03',17,True,white)
        t(36,99,title,36,True,white)
        t(38,177,sub,21,True)
    def foot(s):
        rect(38,1027,910,2,'#D6E4E6')
        t(38,1067,s,16,False,grey)
        c.showPage()
    def pic(im,x,y,w,h):
        c.drawImage(ImageReader(im),x,1100-y-h,w,h)
    data={(r['mode'],int(r['shift'])):r for r in read(OUT/'metrics.csv')}
    assert [int(data[k,0]['first']) for k in ('one','five','five_search')]==[592,928,919]
    heading('01','Dłuższa krawędź pomaga rozpoznać sąsiada','Na 1045 stykach z 86 stron D3 model trafił 928 razy przy pierwszym wyborze.')
    t(38,217,'Po wyrównaniu pasków sprawdzaliśmy 14–27 kandydatów z tej samej strony.',20)
    t(38,249,'Trzy sieci S09b oceniały obrys i nadruk. Zmieniliśmy długość badanego odcinka.',20)
    for j,(label,tag) in enumerate([('Około 5 mm','one'),('Około 25 mm','five')]):
        r=data[tag,0]
        y=321+j*84
        t(38,y,label,21,True)
        rect(240,y-23,476,25,'#E6EDEF')
        rect(240,y-23,4.76*float(r['first_pct']),25,teal if j else '#637C8F')
        t(741,y,r['first']+' / 1045',20)
        t(869,y,format(float(r['first_pct']),'.2f').replace('.',',')+'%',19,True,teal)
    rect(38,452,914,134,mint)
    t(57,498,'336 dodatkowych trafień przy tej samej liczbie pytań',24,True,teal)
    t(57,535,'Zysk wyniósł 32,15 punktu procentowego. Przedział 95% przy losowaniu stron',19)
    t(57,565,'wyniósł od 28,54 do 35,49 punktu. Poprawa na 77 stronach, spadek na 4, remis na 5.',18)
    t(38,651,'Co pozostaje po odrzuceniu niepewnych propozycji?',24,True)
    for j,(n,label,col) in enumerate([('369','poprawnych',teal),('1','błędna',rust),('675','bez decyzji',grey)]):
        x=38+j*305
        t(x,730,n,42,True,col);t(x,768,label,20,True,col)
    t(38,838,'Model wybrał 370 z 1045 połączeń (35,41%). Trafność w tej grupie wyniosła 99,73%.',19)
    t(38,878,'Kiedy ukryliśmy właściwego kandydata, w 9 z 1045 prób model wskazał inny pasek.',19)
    t(38,918,'W obu kontrolach obowiązywał ten sam próg dla danego dokumentu.',19)
    t(38,981,'To wynik lokalny na wybranych stykach. Nie opisuje odsetka odtworzonych stron.',19,True)
    foot('DeepRec D3   •   fizyczne paski   •   ocena po wyrównaniu S08i   •   dokumenty znane z poprzednich prób')
    heading('02','D077 • jak wygląda błędne połączenie?','Model wybrał pasek 12. Numeracja i nadruk na oryginale wskazują pasek 8.')
    t(38,219,'Dwa zestawienia skanów pokazują osobne wycinki. Szare pola leżą poza maskami',19)
    t(38,250,'papieru. Ciemna linia rozdziela wycinki na potrzeby porównania.',19)
    for j,(img,label,col) in enumerate(zip(panels(source,raw,folder),['Wybór   7 + 12','Sąsiedzi   7 + 8','Oryginał D077'],[rust,teal,navy])):
        x=39+j*312
        t(x,314,label,21,True,col)
        rect(x-1,334,281,510,'#C5D1D8')
        pic(Image.fromarray(img),x,335,279,508)
    t(38,895,'Oryginał odszukano na podstawie otoczenia po obu stronach styku. Oba dopasowania',18)
    t(38,925,'różniły się o 1 piksel w poziomie i 2 w pionie. Porównujemy położenie i treść,',18)
    t(38,955,'bez odtwarzania brakujących pikseli. Właściwy sąsiad zajął drugie miejsce.',18)
    foot('D3 / D077   •   środek (622, 2160)   •   przesunięcie wzorca (+22, +10)   •   kontrola S08l.1, okno 228')
    heading('03','Co zmienia przesunięcie o trzy piksele?','Zmiana miejsca odczytu na skanie pomaga ocenić wrażliwość na wyrównanie.')
    t(38,221,'W trzecim wariancie model może wybrać jedno przesunięcie dla wszystkich pięciu',19)
    t(38,253,'okien danego kandydata. Tabela pokazuje trafność pierwszego wyboru przed odmową.',19)
    for j,(tag,label) in enumerate([('','Badany odcinek'),('one','5 mm'),('five','25 mm'),('five_search','25 mm z korektą')]):
        y=321+60*j
        if j==2:rect(38,y-36,914,55,mint)
        t(50,y,label,19,True)
        for k,dy in enumerate([-3,0,3]):
            v=['−3 px','Bez zmiany','+3 px'][k] if not j else format(float(data[tag,dy]['first_pct']),'.2f').replace('.',',')+'%'
            t(413+k*183,y,v,19,j>0,teal if j==2 else navy)
    t(38,579,'Korekta pomaga przy przesunięciu, a przy wyjściowym wyrównaniu traci 9 trafień.',19,True)
    t(38,624,'Przy przesunięciu +3 px i ukryciu właściwego sąsiada model z korektą wskazał',19)
    t(38,656,'inny pasek 11 razy na 1045 prób (1,05%). Przekroczył roboczy limit 1%.',19)
    t(38,730,'Jak wyznaczono próg?',23,True)
    t(38,770,'Każdą stronę oceniono z progiem dobranym na pozostałych czterech z pięciu grup.',19)
    t(38,801,'Na tych grupach wymagaliśmy co najmniej 95% trafności przyjętych i najwyżej 1%',19)
    t(38,832,'wskazań przy ukrytym sąsiedzie. Próg pozostał stały w próbach z przesunięciem.',19)
    rect(38,874,914,122,mint)
    t(55,914,'Dwie szyby • osobny test fizyczny',22,True,teal)
    t(55,950,'Nowy formularz pozwala opisać wycinki bez podglądania propozycji modelu.',18)
    t(55,979,'Nie mamy jeszcze zdjęć A–B–A tej samej partii ani wyniku dla obu stron ścinka.',18)
    foot('Trening na D2   •   trzy sieci, jedna wspólna decyzja   •   bez automatycznego zatwierdzania połączeń')
    c.save()

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
