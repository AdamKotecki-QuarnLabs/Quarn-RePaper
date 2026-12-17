"""Show median-cost real and simulated examples and the physical transfer measurements."""
from pathlib import Path
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import sys
from edges_s09a import OUT,read

def example(work,real):
    choices=[r for r in read(OUT/'ranks.csv') if r['direction']=='0' and (r['seed']=='real')==real]
    choices.sort(key=lambda r:float(r['rms']))
    r=choices[len(choices)//2]
    p=np.load(work/('input_'+r['seed']+'.npy'))
    names=(work/'names.txt').read_text().splitlines() if real else list(map(str,range(len(p))))
    a=p[names.index(r['query']),4:-4]
    b=-p[names.index(r['partner']),::-1]
    a=a-a.mean()
    def at(k):
        x=b[4+k:55+k]
        x=x-x.mean()
        return np.sqrt(np.mean((x-a)**2))+.1*abs(k),k,x
    err,k,x=min(at(k) for k in range(-4,5))
    return r,a,x

def build(work,out):
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))
    c=Canvas(str(out/'RePaper_S09a.pdf'),pagesize=(990,1050))
    c.setTitle('RePaper • S09a • Czy trening na symulacjach pomaga?')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF';rust='#B34522'
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1050-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<968,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1050-y,s)
    def heading(no,title,sub):
        rect(0,0,990,132,navy)
        t(38,42,'REPAPER     /     S09a      •      SIEĆ KONWOLUCYJNA      /      17.12.2026',17,True,'#9AE8CE')
        t(875,42,no+'  /  03',17,True,white)
        t(36,99,title,36,True,white)
        t(38,177,sub,21,True)
    def foot(s):
        rect(38,971,910,2,'#D6E4E6')
        t(38,1011,s,16,False,grey)
        c.showPage()
    def comma(v,n=2):
        return f'{v:.{n}f}'.replace('.',',')
    heading('01','Czy symulacja pomaga na prawdziwym papierze?','W tym teście sieć uczyła się skuteczniej na samych fizycznych paskach.')
    t(38,216,'Dla każdego z 1045 miejsc na 86 stronach D3 wybieraliśmy sąsiada spośród 14–27 pasków.',19)
    t(38,244,'Sieć widziała tylko około 5 mm obrysu. Paski były wcześniej wyrównane w pionie.',19)
    t(38,307,'Jak często właściwy sąsiad zajął pierwsze miejsce?',24,True)
    t(38,339,'Średnia z trzech powtórzeń. Każdy etap uczenia trwał 12 epok.',18,False,grey)
    warm=read(OUT/'warmup.csv')
    for i,(tag,title,color) in enumerate([('real_then_real','D2 → D2',teal),('real_only','Tylko D2',teal),
          ('virtual_then_real','Symulacja → D2',rust),('virtual_only','Tylko symulacja',grey)]):
        p=np.mean([int(r['first'])/int(r['queries']) for r in warm if r['regime']==tag])*100
        y=394+54*i
        t(38,y,title,19,True)
        rect(259,y-21,549,24,'#EAF0F2')
        rect(259,y-21,549*p/32,24,color)
        t(833,y,comma(p)+'%',21,True,color)
    rect(38,604,913,140,mint)
    t(57,647,'Spadek o 5,42 punktu procentowego',25,True,teal)
    t(57,685,'Wstępny trening na symulacji pogorszył wynik względem samego D2. Przy równej',19)
    t(57,715,'liczbie epok strata wobec D2 → D2 wyniosła 5,45 punktu procentowego.',19)
    t(38,796,'Co dokładnie sprawdziliśmy?',23,True)
    t(38,836,'W D2 zebraliśmy 2415 przykładów z 19 stron. Na D3 osobno potwierdziliśmy styki',19)
    t(38,865,'numeracją i położeniem nadruku względem oryginału. Oceniliśmy jeden odcinek na styk.',19)
    t(38,907,'Nie mierzyliśmy poprawności całej strony ani odczytu liter. D3 było już używane',19,False,grey)
    t(38,936,'w projekcie. Wynik wymaga sprawdzenia na nowych dokumentach i innym urządzeniu.',19,False,grey)
    foot('DeepRec D2 i D3   •   5000 losowań stron   •   95% przedział dla zmiany wobec D2 to od −7,19 do −3,67 p.p.')
    heading('02','Kiedy dwa brzegi pasują zbyt dobrze','Dwie linie pokazują kształt sąsiednich krótkich krawędzi po wyrównaniu.')
    t(38,212,'Dla każdej grupy wybraliśmy parę o środkowej wartości błędu dopasowania.',19)
    for i,real in enumerate((False,True)):
        x=38+467*i
        r,a,b=example(work,real)
        rect(x,248,445,312,'#EFF4F6')
        t(x+15,287,['Symulacja S09','Skan DARPA'][i],22,True)
        t(x+15,321,['Arkusz 304   /   para 19','R086B   /   R142T'][i],16,False,grey)
        for k in [-10,0,10]:
            rect(x+18,419-k*6,404,1,'#C6D5DD')
        for j,(p,color) in enumerate([(a,teal),(b,rust)]):
            c.saveState();c.setStrokeColor(HexColor(color));c.setLineWidth(4 if not j else 2.8)
            if j:c.setDash([6,4])
            path=c.beginPath()
            for u,v in enumerate(p):
                (path.moveTo if u==0 else path.lineTo)(x+18+8*u,1050-419+float(v)*6)
            c.drawPath(path);c.restoreState()
        t(x+15,534,'Błąd dopasowania   '+comma(float(r['rms']))+' px',19,True)
    t(38,594,'Zielona linia ciągła i pomarańczowa przerywana oznaczają przeciwległe brzegi. Skala jest wspólna.',17,False,grey)
    t(38,645,'Trafienia na pierwszym miejscu wśród 376 kandydatów',23,True)
    for x,s in [(44,'Metoda'),(554,'Symulacja'),(776,'DARPA')]:
        t(x,690,s,18,True,grey)
    for i,(name,tag) in enumerate([('Bez uczenia','shape'),('Sieć uczona na symulacji','plain'),('Sieć z dodatkowymi zakłóceniami','jitter')]):
        y=735+43*i
        if i%2==0:rect(38,y-30,913,41,mint)
        t(44,y,name,19)
        for x,k in [(554,'sim'),(776,'real')]:
            z=next(v for v in read(OUT/'transfer.csv') if v['group']==k and v['method']==tag)
            t(x,y,z['first']+' / '+z['queries'],20,True)
    t(38,873,'Na skanie sprawdziliśmy 27 przypuszczalnych par w obu kierunkach. Ich położenie',19)
    t(38,902,'oszacowaliśmy z opublikowanej rekonstrukcji. Część par może być błędna. Nie mamy',19)
    t(38,931,'oryginału sprzed cięcia. Ten wynik służy wyłącznie do diagnozy.',19)
    foot('DARPA Puzzle 1   •   Zhang, Lai i Bächer, AAAI 2012, rys. 2   •   Błąd obejmuje karę za przesunięcie profilu.')
    heading('03','Jak poprawić wirtualną niszczarkę?','Największy problem widać w drobnych zmianach kierunku krawędzi.')
    t(38,216,'Na skanie zmiana kierunku między kolejnymi krokami występuje w 8,9% miejsc.',19)
    t(38,245,'W symulacji jest to 18,8%. To mediany z długich boków po wyprostowaniu ścinków.',19)
    t(38,308,'Różnice między obrysami',24,True)
    for x,s in [(44,'Cecha'),(667,'Skan'),(804,'Symulacja')]:
        t(x,353,s,18,True,grey)
    for i,(name,unit) in enumerate([('Zmiana po 1 pikselu wzdłuż boku',' mm'),('Zmiana po 8 pikselach',' mm'),('Zmiana po 32 pikselach',' mm'),('Zmiany kierunku','%'),('Korelacja lewego i prawego boku',''),('Zmiana po 1 pikselu na krótkim końcu',' mm'),('Zmiana po 8 pikselach na krótkim końcu',' mm'),('Nachylenie krótkiego końca, wartość bezwzględna','')]):
        r=read(OUT/'summary.csv')[i+2]
        y=396+i*43
        if i%2==0:rect(38,y-30,913,41,mint)
        t(44,y,name,18)
        for x,k in [(667,'physical'),(804,'profile')]:
            v=float(r[k])
            t(x,y,(comma(v*100,1) if unit=='%' else comma(v,3))+unit,18,True,rust if i==3 else navy)
    t(38,754,'Drobiny przy krawędzi strony',23,True)
    t(38,793,'Przy kącie podania 0,6° profil DARPA dał 34 fragmenty mniejsze niż 1 mm². Z nich 27',19)
    t(38,822,'dotykało ramki obrazu. Przy kącie 0° zostało 7 drobin wewnętrznych po jednym pikselu.',19)
    t(38,866,'W kolejnym teście trzeba osobno zmierzyć zmiany kształtu przez skanowanie, obroty',19)
    t(38,895,'i wyznaczanie granicy papieru. Nie da się ich oddzielić od działania ostrzy na podstawie',19)
    t(38,924,'jednego skanu. Drobiny pozostają w bilansie pikseli.',19)
    foot('43 obiekty kontrolne z jednego skanu   •   727 obiektów symulowanych   •   727 prostokątów o dopasowanych wymiarach')
    c.save()

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
