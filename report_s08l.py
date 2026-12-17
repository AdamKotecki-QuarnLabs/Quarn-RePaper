"""Private illustrated report for the frozen S08l pilot."""
import sys
from pathlib import Path
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image
from audit_s08l import verify_lock,readrows,OUT
for key,font in [('R','Inter_400Regular'),('B','Inter_700Bold')]:
    fm.registerFont(TTFont(key,'/usr/share/fonts/truetype/artifacts/inter/'+font+'.ttf'))
N='#102D43';G='#006c65';S='#415e71';R='#ad3324';L='#e6f4f0';W='#ffffff'
def run(folder,out):
    folder=Path(folder);verify_lock(folder)
    c=Canvas(str(Path(out)/'RePaper_S08l_raport.pdf'),pagesize=(1000,1230))
    c.setTitle('RePaper S08l  /  Uzupełnianie szczelin przez AI')
    def box(x,y,w,h,co):
        c.setFillColor(HexColor(co));c.rect(x,1230-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,size=19,co=N,b=False):
        font='B' if b else 'R'
        assert fm.stringWidth(s,font,size)+x<978,(x,s)
        c.setFillColor(HexColor(co));c.setFont(font,size);c.drawString(x,1230-y,s)
    def title(page,txt):
        box(0,0,1000,136,N)
        t(42,45,'QUARNLABS     /     REPAPER     •     S08l      /      v0.9.11',17,'#90e5cf',True)
        t(42,102,txt,36,W,True)
        box(42,1165,916,2,'#cedde2')
        t(42,1201,'DeepRec-PR20    /    Fizyczne paski D3 i D2     •     17 grudnia 2026',16,S)
        t(899,1201,f'{page} / 2',16,S,True)
    title(1,'Czy dyfuzja odtwarza brakujący nadruk?')
    t(42,189,'Prostsza sieć osiągnęła lepszy wynik F1 na każdej z 20 stron.',26,G,True)
    t(42,231,'Oba modele potrafią połączyć przerwane kreski, ale dodają też nadruk w miejscach,',21)
    t(42,262,'które na oryginale są puste. Propozycje AI pozostają na osobnych warstwach.',21)
    for j,(s,d) in enumerate([('100 stron','nauka na D3'),('20 stron','test na D2'),('1–8 pikseli','szerokość szczelin')]):
        x=42+310*j;box(x,300,296,105,L);t(x+18,346,s,30,G,True);t(x+18,385,d,19)
    t(42,459,'Ocena ciemnych pikseli w szczelinach',25,N,True)
    rows=readrows(OUT/'summary.csv')[1:4]
    for j,row in enumerate([['Metoda','Precyzja','Czułość','F1','Błędnie dodane']]+
                         [[name]+[f"{100*float(r[k]):.2f}%".replace('.',',') for k in ('precision','recall','f1')]+
                          [f"{int(r['fp']):,}".replace(',',' ')] for name,r in zip(['Interpolacja','Sieć bez dyfuzji','Dyfuzja'],rows)]):
        y=483+j*50;box(42,y,916,49,N if not j else L if j==2 else '#f0f4f6')
        for x,v in zip([58,306,468,616,768],row):
            t(x,y+32,v,18,W if not j else G if j==2 else N,j in (0,2))
    t(42,722,'Precyzja mówi, jaka część dodanego nadruku pasuje do wzorca. Czułość określa,',19,S)
    t(42,750,'ile nadruku ze wzorca odzyskano. F1 to średnia harmoniczna tych dwóch miar.',19,S)
    t(42,797,'Jak sprawdziliśmy wynik',24,N,True)
    for j,s in enumerate(['Wykorzystaliśmy szczeliny pozostałe po złożeniu pasków w S08i. Nie wycinaliśmy',
                          'fragmentów do testu. Przyczyną przerwy może być też niedokładne wyrównanie.',
                          'Zapisaliśmy propozycje przed oceną. Spośród 9 542 okien udało się dopasować',
                          '5 755 do wzorców D2. Oceniliśmy 215 178 z 352 263 możliwych pikseli.',
                          'W ocenionej części dyfuzja trafiła w 58 047 ciemnych pikseli i pominęła 46 377.',
                          'Spośród 86 546 zaproponowanych ciemnych pikseli 28 499 nie ma odpowiednika.']):
        t(42,837+j*29,s,20)
    box(42,1020,916,122,'#fdf1e6')
    t(60,1054,'Gdy modele mogą wstrzymać się od odpowiedzi',20,R,True)
    t(60,1087,'Po próbie wymagaliśmy wyniku ≥ 0,90 z obu sieci. Trafiły 137 razy na 139 propozycji,',18)
    t(60,1117,'ale pokryły tylko 0,13% szukanego nadruku. Próba nie potwierdza odczytu całych znaków.',18)
    c.showPage()
    title(2,'Ten sam fragment przed uzupełnieniem i po nim')
    t(42,180,'Niebieski oznacza ocenianą część szczeliny. Czerwony pokazuje proponowany nadruk.',19)
    t(42,210,'Poniżej każdego wariantu podano sumę błędnych i pominiętych pikseli. Mniej to lepiej.',19)
    xs=[42,229,416,603,790]
    for x,name in zip(xs,['Paski S08i','Interpolacja','Sieć bez dyfuzji','Dyfuzja','Oryginał']):
        t(x,262,name,18,N,True)
    for i,(doc,j,caption) in enumerate([('D020',203,'Dyfuzja ma najmniej błędów w tym fragmencie.'),
                                       ('D012',63,'Sieć bez dyfuzji popełnia tu trzy razy mniej błędów niż dyfuzja.'),
                                       ('D005',209,'Obie sieci dodają zbyt dużo nadruku. Interpolacja jest tu dokładniejsza.')]):
        y=286+i*260
        p=folder/f'D2_{doc}.npz'
        a=np.load(p);r=np.load(p.with_suffix('.ref.npz'));pred=np.load(p.with_suffix('.pred.npz'))
        assert r['ok'][j]
        T=a['T'][j];Y=r['Y'][j];X=a['X'][j]
        for x,m in zip(xs,['scan','linear','direct','diffusion','reference']):
            rgb=np.repeat((Y if m=='reference' else X)[:,:,None],3,axis=-1)
            if m=='scan':
                rgb[T]=[126,199,244]
            elif m!='reference':
                v=pred[m][j]>=.5
                rgb[T]=255;rgb[T&v]=[199,45,31]
                t(x+20,y+187,f"{np.sum((v!=(Y<160))&T)} z {T.sum()}",17,G,True)
            c.drawImage(ImageReader(Image.fromarray(rgb).resize((384,384),Image.Resampling.NEAREST)),x,1230-y-160,160,160)
        t(42,y+187,f'{doc}  /  {j}',17,S,True)
        t(42,y+223,caption,19,N,True)
        box(42,y+239,916,1,'#cedde2')
    t(42,1091,'Trzy celowo wybrane przykłady z 5 755 okien. Wzorzec dopasowano do zachowanej części',18,S)
    t(42,1119,'skanu. Przesunięcie nawet o jeden piksel może zmienić wynik. Okno ma 32 × 32 piksele.',18,S)
    c.showPage();c.save()

if __name__=='__main__':
    run(*sys.argv[1:])
