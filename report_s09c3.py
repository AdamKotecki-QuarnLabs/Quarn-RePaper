"""Evidence report. Renders measured decisions and original pixels."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from PIL import Image
from frame_s09b import fonts

from eval_s09c3 import OUT,read
from trial_s09c3 import pages,URL

def report(pdf,sheets,out):
    fonts()
    results=json.loads((OUT/'results.json').read_text())
    c=Canvas(str(out/'RePaper_S09c3_Astra_Terra.pdf'),pagesize=(990,1290))
    c.setTitle('RePaper  /  Astra i Terra na dziesięciu stronach')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def box(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1290-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=20,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<967,(s,x,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1290-y,s)
    def head(no,title):
        box(0,0,990,130,navy)
        t(37,43,'REPAPER     /     S09c.3      •      17.12.2026',17,True,'#9AE8CE')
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
    a=results['local'];r=results['astra']
    head(1,'Czy model złoży dziesięć stron umowy?')
    t(38,183,'Jeden polski dokument, 4312 ścinków, 31 plansz',25,True)
    lines(226,['Dwa świeże modele otrzymały identyczne obrazy. Miały ustalić liczbę stron, rozdzielić',
               'ścinki i znaleźć sąsiadów. Nie znały oryginału, nie mogły użyć kodu ani OCR.'])
    photo(Image.open(sheets/'trial_e/01.png').crop((0,0,1400,302)),38,297,914,202)
    t(38,553,'Próba E   /   cały kosz',23,True)
    rows=[['Model','Przypisane','Pary wskazane','Pary poprawne','Pełne strony']]
    for name,val in [('6.3 Astra',r),('6.1 Terra',results['terra'])]:
        b=val['joins']['XY'];v=val['sorting']['all']
        rows.append([name,v['assigned'],b['proposed'],b['oriented'],0])
    table(580,rows,[53,247,406,602,804])
    lines(792,['Między obecnymi ścinkami jest 11 159 styków. Poprawna para wymaga prawidłowych',
               'numerów, kierunku i obrotu. Brak wskazania oznacza wstrzymanie decyzji.'])
    box(38,875,914,149,mint)
    t(56,913,'Obserwacje z próby na całym koszu',21,True,teal)
    t(56,958,'Astra oszacowała liczbę stron na 11. Grupa A zawierała 25 ścinków ze strony 1.',18)
    t(56,991,'Wszystkie 39 ścinków grup B, C i D pochodziły ze strony 8. Terra nie podała podziału.',18)
    lines(1084,['Pierwsze 10 stron publicznego projektu umowy o roboty budowlane, załącznik nr 6.',
                'Wirtualne cięcie 4 × 38 mm, 218 losowych braków. Każdy ścinek wyodrębniono',
                'przed próbą. Pokazano tylko jedną stronę papieru, z obrotem o 0° lub 180°.'])
    foot('RePaper   /   S09c.3     •     zestaw E     •     symulacja na rzeczywistym PDF, bez fotografowania kosza')
    head(2,'Czy model rozpozna właściwego sąsiada?')
    t(38,182,'Próba F   /   pięć kandydatur, w tym najwyżej jedna prawidłowa',23,True)
    lines(226,['Inne świeże sesje obu modeli dostały po 40 zadań. Lewe fragmenty były stałe, prawe',
               'pochodziły z tej samej pozycji na różnych stronach. Klucz ustalił położenie i obrót.'])
    photo(Image.open(sheets/'trial_f/01.png').crop((0,0,1160,402)),38,293,914,320)
    t(38,647,'Zadanie 1. Oba modele prawidłowo wybrały D. Litery po obu stronach cięcia łączą się.',18)
    rows=[['Model','Trafienia na 30','Odmowy na 10¹','Błędne przyjęcia','Decyzje²']]
    for name,k in [('6.3 Astra','astra'),('6.1 Terra','terra')]:
        v=a[k];rows.append([name,v['hit'],v['missing_rejected'],v['wrong'],str(v['correct_decisions'])+' / 40'])
    table(690,rows,[53,234,430,635,843])
    lines(903,['¹ Odmowa jest prawidłowa, gdy żaden z pięciu ścinków nie pasuje.',
               '² Suma poprawnych akceptacji i poprawnych odmów. Oba modele zaakceptowały',
               'wszystkie 30 prawdziwych połączeń. Prosty pomiar różnic jasności trafił 28 z 30.'],18)
    box(38,1031,914,139,mint)
    t(55,1070,'Co daje ten wynik',21,True,teal)
    t(55,1110,'Terra jest kandydatem do weryfikacji krótkiej listy par. Ta próba nie mierzy zdolności',18)
    t(55,1141,'wyszukania kandydatów w koszu. Jeden błąd różnicy nie rozstrzyga przewagi modelu.',18)
    foot('Wszystkie 200 wycinków zweryfikowano z oryginałem i maskami. Każdy prawidłowy styk odtwarza piksele PDF.')
    head(3,'Jedna błędna decyzja Terry')
    t(38,185,'Zadanie 10   /   właściwego ścinka nie było wśród kandydatów',23,True)
    lines(230,['Oba modele wskazały E jako najbliższy wariant. Astra go odrzuciła, Terra przyjęła.',
               'Lewa część pochodzi ze strony 3. Wariant E dołącza do niej prawą część ze strony 6.'])
    src=list(pages(pdf));k=read('choices.csv')[9];x,y=int(k['x']),int(k['y'])
    original=Image.fromarray(src[2][y:y+168,x:x+78])
    wrong=Image.open(sheets/'trial_f/02.png').crop((965,1493,1121,1829))
    for j,(im,label,small,clr) in enumerate([(wrong,'Wariant E','3996 + 3623','#AA422A'),(original,'Oryginał','3996 + 4234',teal)]):
        pos=38+j*272
        box(pos,302,250,501,'#EBF1F4')
        t(pos+22,340,label,22,True,clr)
        photo(im.resize((312,672),Image.Resampling.NEAREST),pos+35,363,180,387)
        t(pos+52,782,small,18,True,clr)
    t(600,331,'Położenie w oryginale',21,True)
    area=Image.fromarray(src[2][2190:2430,1270:1980])
    photo(area,600,361,350,120)
    lines3=['Na stronie 3 styk przechodzi','przez słowo „uporządkowania”.','W wariancie E po lewej zostaje','urwana część litery.','', 'Właściwy ścinek 4234 był','w całym koszu. W teście F','celowo usunięto go z piątki.']
    for j,line in enumerate(lines3):t(600,519+32*j,line,18)
    t(38,865,'Kontrola C   /   trzy różne dokumenty z poprzedniej próby',22,True)
    lines(910,['Astra w S09c.2 poprawnie rozpoznała trzy strony i przypisała 801 z 1231 ścinków,',
               'w tym 787 prawidłowo. Terra w powtórzeniu nie podała podziału. Wskazała siedem',
               'fragmentów wspólnej grafiki. Wszystkie pochodziły z D002.'])
    lines(1046,['Próby C i E różnią się również liczbą ścinków, językiem i skalą obrazu. Nie da się',
                'oddzielić wpływu samej typografii. Wyniki dotyczą pojedynczych odpowiedzi.'],18)
    t(38,1158,'Źródło PDF   /   gov.pl, załącznik nr 6 do SWZ, sprawa 01/2024   ↗',18,True,teal)
    c.linkURL(URL,(36,116,811,158),relative=0)
    foot('GPT-6.3 Astra i GPT-6.1 Terra    •    xhigh    •    niezależne sesje    •    bez oceny czasu i kosztu')
    c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
