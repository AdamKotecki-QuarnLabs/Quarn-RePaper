"""Generate the station diagram, capture procedure and empirical results."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts
import sys
def build(qa,out):
    fonts()
    c=Canvas(str(out/'RePaper_S09b.pdf'),pagesize=(990,1100))
    c.setTitle('RePaper • S09b • Dwie strony ścinka')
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
        t(38,42,'REPAPER     /     S09b      •      17.12.2026',17,True,'#9AE8CE')
        t(875,42,no+'  /  03',17,True,white)
        t(36,99,title,36,True,white)
        t(38,177,sub,21,True)
    def foot(s):
        rect(38,1027,910,2,'#D6E4E6')
        t(38,1067,s,16,False,grey)
        c.showPage()
    def pic(im,x,y,w,h):
        c.drawImage(ImageReader(im),x,1100-y-h,w,h)
    heading('01','Dwie szyby, dwa zdjęcia, jeden układ','Najlepiej zostawić ramkę w miejscu i fotografować ją kolejno z obu stron.')
    t(38,212,'Poniżej widok z boku podczas wykonywania zdjęcia A. Odstępy powiększono dla czytelności.',18,False,grey)
    rect(38,242,914,358,'#F1F5F7')
    rect(247,269,116,48,navy);rect(282,317,46,16,teal);rect(272,333,66,7,navy)
    for x in [125,485]:
        line(305,341,x,456,'#85ADA8',2)
    for x in [84,454]:
        rect(x,380,72,12,'#DF9137')
        for u in [0,25,50]:
            line(x+u+10,398,x+u+16,414,'#DF9137')
    rect(81,424,449,19,'#95C6D9')
    rect(81,484,449,19,'#95C6D9')
    for x in [81,482]:
        rect(x,460,48,6,navy)
    for x,w in [(148,66),(238,47),(314,83),(421,35)]:
        rect(x,460,w,6,'#B36819')
    rect(81,546,449,12,'#1960BD')
    for y,s in [(302,'Aparat prostopadle do ramki'),(389,'Światło rozproszone z boków'),
                (439,'Przezroczysta płyta A'),(469,'Ramka i jedna warstwa ścinków'),
                (499,'Przezroczysta płyta B'),(558,'Matowe niebieskie tło')]:
        line(542,y-6,575,y-6,'#83A1B3',1.5)
        t(588,y,s,18,True if y==469 else False)
    steps=[
      ('1   Przygotuj ramkę','Wydrukuj załącznik A4 dwustronnie w skali 100%, z obrotem po długiej krawędzi.',
       'Zmierz linię 100 mm i sprawdź krzyżyki pod światło. Wytnij okno 160 × 237 mm.'),
      ('2   Zacznij od 20–40 ścinków','Rozsyp je w jednej warstwie. Rozsuń stykające się fragmenty, zostaw 5 mm przy ramce.',
       'Zamknij płyty bez przesuwania i zabezpiecz na obwodzie. Nie zasłaniaj znaczników.'),
      ('3   Zrób zdjęcia A, B i ponownie A','Przenoś niebieskie tło za fotografowaną płaszczyznę. Unikaj odblasków i lampy błyskowej.',
       'Pokaż osiem znaczników. Zapisz pełne zdjęcia bez kadrowania i bez ręcznego odbijania.')]
    for j,(s,d,e) in enumerate(steps):
        y=653+j*126
        t(38,y,s,23,True,teal)
        t(38,y+36,d,19)
        t(38,y+65,e,19)
    foot('Jeżeli trzeba obrócić zestaw, obracaj go w całości. Przesunięcie ścinków wymaga powtórzenia zdjęć.')
    heading('02','Jak rozpoznać ten sam ścinek po odwróceniu?','Znaczniki wyznaczają położenie ramki. Obrysy pomagają wykryć ruch papieru.')
    t(38,211,'Przykład cyfrowy wykorzystuje rzeczywiste kształty DARPA i sztucznie puste odwroty.',19)
    for i,(tag,title) in enumerate([('A','A  •  pierwsza strona'),('B','B  •  widok z tyłu'),('B_overlay_only','B  •  po odbiciu')]):
        x=38+309*i
        t(x,265,title,20,True)
        im=Image.open(qa/'fixed'/(tag+'.png')).crop((0,0,1920,1422))
        im.thumbnail((870,645))
        pic(im,x,289,290,215)
    t(38,546,'Odbicie służy wyłącznie do porównania położeń. Obraz do odczytu zachowuje kierunek pisma.',18,False,grey)
    t(38,596,'Kontrola cyfrowa na 48 fragmentach',24,True)
    for x,s in [(45,'Warunek'),(570,'Dobre pary'),(725,'Błędne'),(835,'Bez pary')]:
        t(x,644,s,17,True,grey)
    for j,(s,a,b,d) in enumerate([('Układ nieruchomy',48,0,0),('6 przesuniętych o 2 mm',42,0,6),
                                   ('6 brakujących na zdjęciu B',42,0,6),('6 przesuniętych na powtórnym A',42,0,6),
                                   ('46 zamienionych miejscami',2,1,45)]):
        y=683+j*40
        if not j%2: rect(38,y-28,914,38,mint)
        t(45,y,s,18)
        for x,v in [(612,a),(750,b),(865,d)]:
            t(x,y,str(v),19,True,rust if x==750 and v else navy)
    t(38,890,'Jedna zamiana pozostała niewykryta.',22,True,rust)
    t(38,927,'Nie akceptuj par wyłącznie na podstawie ich położenia. Sprawdź obrazy A i B, szczególnie gdy',18)
    t(38,956,'fragmenty są podobne albo się dotykają. Zdjęcie A2 pomaga wykryć ruch, lecz go nie wyklucza.',18)
    t(38,994,'Każdą partię fotografuj oddzielnie. Strona A ramki może zawierać zarówno awersy, jak i rewersy.',17,False,grey)
    foot('Progi robocze po pierwszej próbie   •   zgodność masek ≥ 90%   •   środki do 0,25 mm   •   brak próby fizycznej')
    heading('03','Nadruk pomaga wybrać sąsiada','Na D3 połączenie obrysu z nadrukiem dało 55,92% pierwszych trafień.')
    t(38,221,'Każda sieć widzi około 5 mm krawędzi już wyrównanych pasków. Wybiera jeden z 14–27',20)
    t(38,252,'fragmentów tej samej strony. Test obejmuje 1045 miejsc na 86 stronach i trzy powtórzenia.',20)
    t(38,311,'Trafność na fizycznych paskach',24,True)
    for i,(name,first,five) in enumerate([('Sam obrys',28.64,62.71),('Sam nadruk',37.19,79.46),('Oba sygnały',55.92,88.84)]):
        y=400+i*75
        t(38,y,name,21,True)
        rect(220,y-19,425,20,'#EAF0F2');rect(220,y-19,425*first/100,20,teal)
        t(674,y,('%.2f'%first).replace('.',',')+'%',21,True,teal)
        t(837,y,('%.2f'%five).replace('.',',')+'%',21,True)
    t(658,354,'Pierwszy wybór',16,True,grey)
    t(812,354,'W piątce',16,True,grey)
    rect(38,595,914,140,mint)
    t(55,636,'+27,27 punktu procentowego po dodaniu nadruku',24,True,teal)
    t(55,675,'Poprawa na 75 stronach, pogorszenie na 4 i remis na 7. Przedział 95% dla zmiany',19)
    t(55,704,'to od +23,58 do +30,88 punktu procentowego przy losowaniu całych stron.',19)
    t(38,788,'Co się dzieje, gdy zniekształcimy brzegi?',23,True)
    t(38,829,'Po sztucznym odkształceniu obu profili w ten sam sposób wynik spadł do 49,86%.',19)
    t(38,860,'Przy niezależnych odkształceniach spadł do 27,97%. To próba wrażliwości modelu.',19)
    t(38,915,'D2 i D3 obejmują paski. Test nie mierzy jakości zdjęć przez szyby, dopasowania obu stron',18,True)
    t(38,945,'tego samego ścinka ani skuteczności odtworzenia całej kartki.',18,True)
    t(38,990,'W treningu wykorzystano 2415 okien z 19 stron D2. D3 było wcześniej używane w projekcie.',17,False,grey)
    foot('DeepRec D2 i D3   •   styki wybrane według numeracji oraz zgodności nadruku z oryginałami   •   wyniki rozwojowe')
    c.save()

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
