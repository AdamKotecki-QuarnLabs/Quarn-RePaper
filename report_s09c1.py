"""Generate the evidence report from the saved model answer and the D002 scan."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts
from blind_s09c1 import OUT,sha

def report(work,sheets,out):
    fonts()
    results=json.loads((OUT/'results.json').read_text())
    assert results['reference']==results['astra']['order']==results['repaper']['order']
    assert sha(work/'astra.png')==sha(work/'repaper.png')
    c=Canvas(str(out/'RePaper_S09c1_Astra.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  GPT-6.3 Astra i 28 pasków D002')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09c.1      •      17.12.2026',17,True,'#9AE8CE')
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
    head(1,'Astra ułożyła wszystkie 28 pasków')
    t(38,188,'Jedna fizycznie zniszczona strona, jeden prompt, bez podpowiedzi po odpowiedzi.',21,True)
    t(38,233,'Agent otrzymał sześć plansz z losowymi numerami pasków. Miał dostęp do ich widoku.',19)
    t(38,265,'Instrukcja wykluczała programowanie, OCR, Internet i korzystanie z innych plików.',19)
    for i,row in enumerate([('Miara','GPT-6.3 Astra','RePaper S08i'),('Połączenia od lewej do prawej','27 / 27','27 / 27'),('Paski na właściwym miejscu','28 / 28','28 / 28'),('Najdłuższy poprawny ciąg','28 pasków','28 pasków')]):
        y=329+57*i
        box(38,y-36,914,54,mint if i else navy)
        for j,s in enumerate(row):
            t([53,518,752][j],y,s,19,not i or j>0,white if not i else teal if j else navy)
    t(38,586,'Co widział agent?',25,True)
    t(38,626,'Poniżej fragmenty dwóch z sześciu plansz. Numery nie zdradzały kolejności.',19)
    for i in [1,2]:
        im=Image.open(sheets/f'{i}.png')
        photo(im.crop((0,0,im.width,382)),38,654+(i-1)*205,914,197)
    t(38,1090,'To celowo wybrany D002 z czytelnym tekstem i rysunkiem. Znaliśmy wynik S08i.',19)
    t(38,1125,'Paski były już wyodrębnione, kompletne i skierowane górą do góry. Próba nie obejmuje',19)
    t(38,1160,'rozpoznawania ścinków na zdjęciu, cięcia w kratkę, braków ani mieszania stron.',19)
    foot('DeepRec D2 / D002    •    jeden agent GPT-6.3 Astra, oddzielny kontekst    •    wynik dla jednej strony')
    head(2,'Czy agent odczytał treść?')
    t(38,187,'Zgadzały się tytuł, data i wszystkie 41 słów w trzech sprawdzonych zdaniach.',21,True)
    t(38,230,'Poniżej zestawiamy odpowiedź z fragmentami skanu sprzed zniszczenia.',19)
    ref=Image.open(work/'original.png')
    t(38,290,'Pierwsze dwa zdania treści głównej',23,True)
    photo(ref.crop((924,295,2380,510)),38,312,914,146)
    box(38,477,914,130,mint)
    for k,s in enumerate(['“I know you are all waiting to get started, and I’m doing my best to get you out there', 'as soon as possible. I’ve started scheduling and everyone has schools in the works.”']):
        t(57,529+36*k,s,20,False,teal)
    t(38,674,'Zdanie z dolnej połowy wybrane przez agenta',23,True)
    photo(ref.crop((540,2436,2100,2522)),38,702,914,64)
    box(38,784,914,74,mint)
    t(57,831,'“Several South American countries also have semester programs.”',20,False,teal)
    t(38,923,'Jak sprawdziliśmy kolejność?',24,True)
    for k,s in enumerate(['Po zapisaniu odpowiedzi dopasowaliśmy nadruk z wnętrza każdego paska do oryginału.',
                          'Wszystkie 28 położeń zgadzało się z numeracją korpusu. Agent oznaczył wszystkie',
                          '27 połączeń jako pewne. RePaper otrzymał te same paski w tym samym przetasowaniu,',
                          'w postaci obrazów i masek. Obie metody wskazały identyczną kolejność.']):
        t(38,969+k*33,s,19)
    t(38,1146,'Ocena dotyczy trzech zdań. Pozostałego tekstu agent nie przepisywał.',20,True)
    foot('Wycinki z D002.TIF    •    zielone pola zawierają odpowiedź modelu    •    pominięto podział wierszy')
    head(3,'Rekonstrukcja według kolejności Astry')
    photo(Image.open(work/'astra.png'),38,155,914,985)
    t(38,1171,'Po odpowiedzi RePaper wyrównał i wyświetlił paski. Na stykach widać przesunięcia.',19)
    t(38,1200,'Obie kolejności dały ten sam obraz. Nie wygenerowano żadnych liter.',19)
    foot('Wizualizacja z oryginalnych skanów pasków    •    składanie obrazu przez procedurę S08i')
    head(4,'Skan przed zniszczeniem')
    photo(ref,38,151,914,1048)
    foot('DeepRec D2 / D002.TIF    •    dokument referencyjny nie wchodził do zestawu obrazów dla agenta')
    c.save()

if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
