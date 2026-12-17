"""Private visual audit of all changed mosaics in the S08k release."""
import csv,sys,zipfile,io
from pathlib import Path
from collections import defaultdict
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from match_s08i import reference,index,verify,digest
from report_s08k import OUT,load

NAVY='#122D42'; TEAL='#006C65'; RED='#A03622'; MUTED='#455F70'; LIGHT='#EDF3F5'
for f,name in [('R','DejaVuSans'),('B','DejaVuSans-Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/dejavu/'+name+'.ttf'))
labels={'main':'Oba pasy','free':'Bez progów','line':'Szeroki pas','narrow':'Wąski pas',
        'consensus':'Jednomyślność','base':'S08i'}


def pl(x):
    return str(x).replace('.',',')


def pct(x):
    return pl(f'{float(x):.2f}')+'%' if x else 'brak pomiaru'


def run(archive,raw,out):
    verify(archive)
    out=Path(out); raw=Path(raw)
    pages=load(OUT/'pages.csv')
    base={(p['group'],p['doc']):p for p in pages if p['method']=='base'}
    changes=defaultdict(list)
    for p in pages:
        if p['shift']!='0':
            changes[p['file']].append(p)
    for p in load(OUT/'whole.csv'):
        if digest(raw/p['image'])!=p['sha256']:
            raise ValueError('File mismatch')
    with (out/'RePaper_S08k_wyniki.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(['Korpus','Strona','Paski','Pierwszy S08i','Pierwszy S08k','Pełna kolejność S08i',
                         'Pełna kolejność S08k','Prawidłowe styki S08i','Prawidłowe styki S08k','Potwierdzone nadrukiem S08k',
                         'Sprzeczne S08k','Nieustalone S08k','Oryginał pokryty S08i (%)','Oryginał pokryty S08k (%)',
                         'Zmiana (p.p.)','Rekonstrukcja pokryta S08i (%)','Rekonstrukcja pokryta S08k (%)','Zmiana odwrotna (p.p.)'])
        for p in pages:
            if p['method']!='main':
                continue
            g,d=p['group'],p['doc']; b=base[g,d]
            writer.writerow([g,d,p['strips'],b['first'],p['first'],b['index_ok'],p['index_ok'],b['index_good'],p['index_good'],
                             p['consistent'],p['conflict'],p['unknown'],pl(b['ref_pct']),pl(p['ref_pct']),pl(p['delta_ref']),
                             pl(b['rec_pct']),pl(p['rec_pct']),pl(p['delta_rec'])])
    c=Canvas(str(out/'RePaper_S08k_porownanie.pdf'),pagesize=(1220,860),pageCompression=1)
    c.setTitle('RePaper S08k  |  Gdzie zaczyna się strona?')
    c.setAuthor('QuarnLabs  /  RePaper')
    def text(x,y,s,size=16,bold=False,color=NAVY):
        font='B' if bold else 'R'
        assert x+pdfmetrics.stringWidth(s,font,size)<=1200,(s,x)
        c.setFillColor(HexColor(color)); c.setFont(font,size); c.drawString(x,860-y,s)
    def rect(x,y,w,h,color):
        c.setFillColor(HexColor(color));c.rect(x,860-y-h,w,h,stroke=0,fill=1)
    def heading(n,section,title):
        rect(0,0,1220,6,TEAL)
        text(36,36,'QUARNLABS    /    REPAPER     •     S08k     /     '+section,14,True,TEAL)
        text(972,36,'17.12.2026    /    v0.9.10',14,True,MUTED)
        text(36,81,title,29,True)
        rect(36,815,1148,1,'#C6D7DE')
        text(36,842,'DeepRec-PR20    /    D2 + D3    •    Fizyczne paski, znany pion, osobny komplet dla każdej strony',13,False,MUTED)
        text(1112,842,f'{n:02} / 21',14,True,MUTED)
    heading(1,'WYNIK PRÓBY','Jedna poprawiona kolejność na osiem przesuniętych stron')
    text(36,119,'Sprawdziliśmy 2799 pasków ze 120 dokumentów. Algorytm szukał styku o najsłabszej ciągłości nadruku.',17)
    text(36,146,'Zapisaliśmy wszystkie układy przed porównaniem ze skanami oryginałów. Każdy obraz S08i odtworzyliśmy identycznie.',17)
    for j,(value,info) in enumerate([('104 → 105','pełnych kolejności wg numeracji'),('2644 → 2645','poprawnych połączeń z 2679'),('25 → 25','stron z potwierdzeniem wszystkich styków')]):
        x=36+386*j
        rect(x,175,375,93,LIGHT);text(x+15,217,value,27,True,TEAL);text(x+15,247,info,15)
    text(36,308,'Co zmieniło się w trzech rekonstrukcjach?',21,True)
    for i,(doc,note) in enumerate([('D028','Pasek 1 wrócił na lewy brzeg tabeli. Dla 4 z 24 połączeń brakuje potwierdzenia w nadruku.'),
                                   ('D074','Prawa część artykułu nadal jest po lewej. Obie miary zgodności obrazu spadły o ponad 10 p.p.'),
                                   ('D010','Otwory po lewej stronie oryginału trafiły w środek. Miary zmieniły się w przeciwnych kierunkach.')]):
        y=345+i*32
        text(36,y,doc,16,True,TEAL if not i else RED);text(116,y,note,16)
    text(36,454,'Porównanie reguł wyboru początku',21,True)
    for i,r in enumerate([None]+load(OUT/'summary.csv')):
        y=471+i*30
        if not i or i%2==0:
            rect(36,y,1148,30,NAVY if not i else LIGHT)
        cols=['Metoda','Zmiany','Naprawy','Utracone','Pełne / 120','Styki / 2679'] if not i else [
            labels[r['method']]+(' *' if i==6 else ''),*[r[k] for k in ('changed','fixed','lost','index_ok','index_good')]]
        for x,s in zip([50,390,540,705,870,1030],cols):
            text(x,y+21,s,15,i in (0,2),'#FFFFFF' if not i else TEAL if i==2 else NAVY)
    text(36,709,'* Po obejrzeniu wyników sprawdziliśmy wymóg zgodności obu pasów osobno i razem. Pozostała tylko zmiana D028.',15)
    text(36,737,'Utrzymujemy S08i jako punkt odniesienia. Wynik wymaga sprawdzenia na kolejnych dokumentach.',16,True,TEAL)
    text(36,773,'Strony 2–4 pokazują metodę główną, strony 5–21 pozostałe zmiany kontrolne. Obrazy w kolumnach skalowano osobno.',14,False,MUTED)
    text(36,796,'Pokrycie to odsetek ciemnych pikseli z odpowiednikiem w promieniu 4 px po dopasowaniu przy wysokości 1400 px. Nie mierzy odczytu słów.',14,False,MUTED)
    c.showPage()
    def photo(im,x):
        im.thumbnail((1400,1780),Image.Resampling.LANCZOS)
        buf=io.BytesIO();im.save(buf,'JPEG',quality=90);buf.seek(0)
        rect(x,153,372,533,LIGHT)
        c.drawImage(ImageReader(buf),x+4,860-682,364,525,preserveAspectRatio=True,anchor='c')
    with zipfile.ZipFile(archive) as z:
        refs={(g,d):f for g in ('D2','D3') for d,_,f in index(z,g)}
        first=['D3_D028_24.png','D3_D074_21.png','D3_D010_13.png']
        for n,file in enumerate(first+sorted(set(changes)-set(first)),2):
            rows=changes[file];p=rows[0];g,d=p['group'],p['doc']; b=base[g,d]
            ok=p['index_ok']=='1'
            title='Przywrócona kolejność' if ok else ('Utrata poprawnej kolejności' if b['index_ok']=='1' else 'Kolejność nadal błędna')
            heading(n,'PRÓBA GŁÓWNA' if n<5 else 'KONTROLA',g+'  /  '+d+'     '+title)
            text(36,111,'Ten układ wybrały następujące reguły  •  '+'   /   '.join(labels[q['method']] for q in rows),15,False,MUTED)
            text(36,142,'Oryginał',17,True)
            photo(Image.fromarray(reference(z,refs[g,d])),36)
            text(36,713,'Pokrycie oryginału',16,True)
            text(36,740,'Pokrycie rekonstrukcji',16,True)
            for x,q,name in [(424,b,'S08i'),(812,p,'S08k' if n<5 else 'Kontrola')]:
                text(x,142,f"{name}   /   pierwszy pasek {q['first']} z {q['strips']}",17,True)
                with Image.open(raw/q['file']) as im:
                    photo(im,x)
                for j,k in enumerate(['ref','rec']):
                    text(x,713+j*27,pct(q[k+'_pct']),16,True)
                    if x==812 and q['delta_'+k]:
                        a=float(q['delta_'+k]); text(x+135,713+j*27,pl(f'{a:+.2f}')+' p.p.',16,True,TEAL if a>=0 else RED)
            text(36,775,f"Zgodne z numeracją   {b['index_good']} → {p['index_good']} z {int(p['strips'])-1} połączeń.",16,True,TEAL if ok else RED)
            text(36,799,f"Po zmianie nadruk potwierdza {p['consistent']} połączeń. Rozbieżne połączenia  {p['conflict']}    /    Brak rozstrzygnięcia  {p['unknown']}.",15,False,MUTED)
            c.showPage()
    c.save()


if __name__=='__main__':
    run(*sys.argv[1:])
