"""Two-page engineering note, including measured silhouettes at the same scale."""
from pathlib import Path
import numpy as np
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import csv,sys,json
from ends_s08l2 import parts,straighten
from shred_s09 import partition,pieces
from profile_s09 import OUT

def rows(file):
    with (OUT/file).open() as f:
        return list(csv.DictReader(f))

def build(folder,batch,out):
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))
    c=Canvas(str(out/'RePaper_S09.pdf'),pagesize=(990,1070))
    c.setTitle('RePaper • S09 • Jak wiernie odtwarzamy kształt ścinków?')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1070-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<966,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1070-y,s)
    def heading(no,title,sub):
        rect(0,0,990,132,navy)
        t(38,42,'REPAPER     /     S09      •      WIRTUALNA NISZCZARKA      /      17.12.2026',17,True,'#9AE8CE')
        t(875,42,no+'  /  02',17,True,white)
        t(36,99,title,36,True,white)
        t(38,177,sub,21,True)
    def pic(im,x,y,w,h):
        c.drawImage(ImageReader(im),x,1070-y-h,w,h)
    heading('01','Jak wiernie odtwarzamy kształt ścinków?','112 obrysów do kalibracji i 43 do porównania. Wszystkie z jednego skanu DARPA.')
    t(38,211,'Pokazujemy po cztery pierwsze kwalifikujące się fragmenty w tej samej skali. Kolor oznacza źródło.',18,False,grey)
    records=rows('shapes.csv')
    actual={k:a[:,:,3]>0 for k,a in parts(folder)}
    for j,(group,title,color) in enumerate([('physical','Skan DARPA','#173850'),('profile','Symulacja','#007B6F'),('rectangles','Proste cięcia','#8397A5')]):
        x=38+j*311
        rect(x,245,290,360,'#F1F5F7')
        t(x+18,284,title,22,True,color)
        keys=[p['region'] for p in records if p['group']==group][:4]
        if j:
            lab=partition((2600,2100),'darpa',400,110,j==2)
            observed={}
            for k,_,_,m in pieces(lab):
                if str(k) in keys:
                    a=np.zeros((*m.shape,4),'uint8')
                    a[:,:,3]=m*255
                    observed[str(k)]=straighten(a)[:,:,3]>0
        else:
            observed=actual
        for i,k in enumerate(keys):
            m=observed[k]
            rgb=np.full((*m.shape,3),[241,245,247],dtype='uint8')
            rgb[m]=list(bytes.fromhex(color[1:]))
            pic(Image.fromarray(rgb),x+18+i*65,308,97*.57,len(m)*.57)
    t(38,654,'Rozbieżność względem skanu w milimetrach',25,True)
    t(38,688,'Im mniej, tym bardziej podobne są rozkłady danej cechy. Zero oznacza pełną zgodność.',19)
    for x,s in [(48,'Cecha'),(512,'Proste cięcia'),(726,'Symulacja')]:
        t(x,736,s,18,True,grey)
    met=rows('metrics.csv')
    for j,key in enumerate(['Szerokość ścinka','Długość całkowita','Odchylenie długiego boku od prostej','Nierówność krótkiego boku']):
        y=780+j*44
        if j%2==0:
            rect(38,y-30,913,41,mint)
        t(48,y,key,19)
        for k,m in enumerate([met[j],met[j+4]]):
            t([512,726][k],y,format(float(m['distance_mm']),'.3f').replace('.',','),20,True,[navy,teal][k])
    t(38,957,'Próba obejmuje 727 symulowanych ścinków i 762 prostokąty. Odrzucono 33 inne obszary symulacji.',17,False,grey)
    t(38,986,'Porównanie dotyczy czterech cech obrysu. Nie mierzy skuteczności składania dokumentu.',18,True)
    t(38,1031,'DARPA Puzzle 1   /   400 dpi   •   Pięć losowań   •   Odległość Wassersteina pierwszego rzędu',16,False,grey)
    c.showPage()
    heading('02','Czy samo przecięcie tworzy przerwę?','Po idealnym cięciu w każdym z czterech profili odzyskaliśmy wszystkie 8 316 000 pikseli.')
    t(38,211,'Złożyliśmy obraz według zapisanego klucza. Test sprawdza poprawność mapy położeń.',20)
    base=batch/'darpa_damage'/'private'
    a=np.array(Image.open(base/'source.png'))
    s=np.array(Image.open(base/'status.png'))
    z=np.load(base/'owners.npy')
    b=a.copy()
    b[s==1]=[231,135,31]
    b[s==2]=[187,54,93]
    edge=np.zeros_like(s,bool)
    edge[:,1:]|=z[:,1:]!=z[:,:-1]
    edge[1:]|=z[1:]!=z[:-1]
    e=a.copy()
    e[edge]=[0,117,127]
    for i,(name,img) in enumerate([('Oryginał D001',a),('Linie cięcia',e),('Symulowane straty',b)]):
        x=38+309*i
        t(x,268,name,21,True)
        pic(Image.fromarray(img[1200:1480,1000:1300]),x,288,290,271)
    rect(38,584,16,16,'#00757F')
    t(63,599,'Granica ścinków',17)
    rect(347,584,16,16,'#E7871F')
    t(372,599,'Ubytek brzegu',17)
    rect(656,584,16,16,'#BB365D')
    t(681,599,'Brak całego ścinka',17)
    t(38,663,'Bilans symulacji dla całej strony D001',25,True)
    for x,s in [(44,'Profil'),(367,'Fragmenty'),(556,'Poniżej 1 mm²'),(775,'Zgubione')]:
        t(x,710,s,17,True,grey)
    for j,r in enumerate(p for p in rows('audit.csv') if p['mode']=='damage'):
        y=753+43*j
        p=json.loads((batch/(r['profile']+'_clean')/'private'/'key.json').read_text())['parts']
        if j%2==0:
            rect(38,y-30,913,41,mint)
        t(44,y,['D2 · paski','4 × 38 mm','2 × 12 mm','DARPA'][j],20,True)
        for x,v in [(367,len(p)),(556,sum(z['original_area']<(300/25.4)**2 for z in p)),(775,len(p)-int(r['visible_pieces']))]:
            t(x,y,str(v),20)
    t(38,936,'Liczby obejmują drobiny przy brzegu. Wariant strat ma 4% szansy zgubienia każdego fragmentu',18)
    t(38,963,'i 15% szansy usunięcia piksela na wewnętrznym brzegu. To parametry testowe dobrane ręcznie.',18)
    t(38,997,'D2 wyznacza szerokość pasków. Profile 4 × 38 i 2 × 12 mm wykorzystują wymiary katalogowe.',17,False,grey)
    t(38,1031,'DeepRec D2 / D001   •   Oryginał 2520 × 3300 px   •   300 dpi   •   Kąt 0,6°   •   Ziarno 42',16,False,grey)
    c.showPage()
    c.save()

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
