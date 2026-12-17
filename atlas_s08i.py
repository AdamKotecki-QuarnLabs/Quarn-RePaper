"""Polish atlas for the frozen S08i release. Run in the workspace above repo/ after plates_s08i.py."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab import rl_config
from PIL import Image
from pathlib import Path
import json,csv,sys
rl_config.useA85=0
for font,suf in [('R',''),('B','-Bold')]:
 pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suf+'.ttf'))
W,H=1030,900
C=canvas.Canvas('RePaper_S08i_porownanie.pdf',pagesize=(W,H),pageCompression=1)
C.setTitle('RePaper S08i  |  Oryginały i rekonstrukcje 120 dokumentów')
C.setAuthor('QuarnLabs  /  RePaper')
navy='#102E42';dark='#233C4F';teal='#00695D';mint='#E1F3EE';gray='#526A79';line='#C7D5DB';lite='#EFF4F6';red='#B73D22';white='#FFFFFF';amber='#976000';gold='#F4E9CD'
colors={'consistent':teal,'conflict':red,'partial':amber,'unknown':'#ADBBC3','end':white}
labels={'consistent':'Zgodne wszystkie styki','conflict':'Rozbieżność','partial':'Ocena częściowa'}
def box(x,y,w,h,c):
 C.setFillColor(HexColor(c)); C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def t(x,y,s,sz=12,f='R',c=dark,align='l'):
 s=str(s);C.setFont(f,sz);C.setFillColor(HexColor(c))
 width=pdfmetrics.stringWidth(s,f,sz)
 x-=width*(.5 if align=='c' else 1 if align=='r' else 0)
 if x<12 or x+width>W-12:print('outside',s)
 C.drawString(x,H-y,s)
def p(x,y,s,w=440,sz=13):
 line=''
 for wd in s.split():
  if pdfmetrics.stringWidth(line+' '+wd,'R',sz)>w:
   t(x,y,line,sz);y+=sz*1.48;line=''
  line=(line+' '+wd).strip()
 t(x,y,line,sz);return y
def head(n,tag):
 box(0,0,W,5,teal);t(35,32,'QUARNLABS     /     REPAPER     /     S08i',11,'B',teal)
 t(995,32,tag,11,'B',gray,'r')
 box(35,858,960,1,line)
 t(35,881,'DeepRec-PR20    /    Skany fizycznych pasków    /    17.12.2026',10,'R',gray)
 t(995,881,str(n)+'  /  122',11,'B',navy,'r')
 if n>2:
  t(820,881,'Wróć do indeksu',10,'B',teal,'r'); link(702,861,130,27,'index')
def link(x,y,w,h,d):
 C.linkRect('',d,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def plate(path,x,y,w,h):
 with Image.open(path) as im: a,b=im.size
 scale=min(w/a,h/b); w0=a*scale; h0=b*scale
 off=x+(w-w0)/2; top=y+(h-h0)/2
 box(off-1,top-1,w0+2,h0+2,line);C.drawImage(str(path),off,H-top-h0,w0,h0)
 return off,w0
src=Path('repo/docs/S08i')
def read(f):return list(csv.DictReader((src/f).open()))
pages=read('pages.csv'); strips=read('strips.csv'); res=json.loads((src/'results.json').read_text())
def key(r):return r['group']+'_'+r['doc']
def page(n,r):
 g,doc=r['group'],r['doc'];tag=key(r);status=r['image']
 ss=[s for s in strips if key(s)==tag]
 C.bookmarkPage(tag); C.addOutlineEntry(g+'  /  '+doc,tag,1)
 head(n,'S-ISRI-OCR     /     próba techniczna' if g=='D2' else 'S-CDIP     /     próba główna')
 t(35,69,g+'   /   '+doc,24,'B',navy)
 t(995,65,('Brak oceny styków' if int(r['located'])==0 else labels[status]),16,'B',colors[status],'r')
 t(35,98,'Oryginał',14,'B',navy); t(529,98,'Rekonstrukcja',14,'B',navy)
 t(500,98,'Pokrycie nadruku    '+whole[tag]['ref_pct'].replace('.',',')+'%    /    '+whole[tag]['rec_pct'].replace('.',',')+'%',10,'R',gray,'r')
 t(995,98,r['strips']+' pasków   /   '+r['located']+' zlokalizowano na wzorcu',10,'R',gray,'r')
 box(35,110,466,590,lite);box(529,110,466,590,lite)
 for j,kind in enumerate(('ref','rec')):
  plate(Path('plates8i')/f'{tag}_{kind}.jpg',41+j*494,116,454,578)
 t(35,724,'Kolejność od lewej',12,'B',navy)
 t(995,724,'Zgodność z numeracją korpusu   '+r['index_good']+' / '+str(len(ss)-1),11,'B',gray,'r')
 w=960/len(ss)
 for i,s in enumerate(ss):
  x=35+i*w
  box(x,736,w-2,25,lite)
  t(x+(w-2)/2,753,s['strip'],11,'B',navy,'c')
  if s['next_index_ok']=='0':box(x+w-4,736,5,25,red)
  if i<len(ss)-1:box(x+w/2,766,w-2,7,colors[s['next_image']])
 for x,k,txt in [(35,'consistent','zgodnych'),(205,'conflict','rozbieżnych'),(397,'unknown','bez oceny')]:
  box(x,790,16,6,colors[k]);t(x+24,797,r[k]+' '+txt,11,'B',dark)
 t(995,797,'Czerwona kreska między numerami oznacza przerwę w numeracji.',10,'R',gray,'r')
 bad=[s['strip']+' → '+ss[i+1]['strip'] for i,s in enumerate(ss) if s['next_image']=='conflict']
 if tag=='D3_D049': msg='Lokalizacja nadruku potwierdza kolejność 19 → 21 → 20 → 22. Cztery inne styki pozostały bez oceny.'
 elif int(r['located'])==0:msg='Brak podstaw do oceny sąsiedztw na podstawie nadruku. Porównanie całych obrazów jest dostępne niezależnie.'
 elif tag in cyclic:msg='Przesunięty początek strony według indeksu. Pierwszy pasek w rekonstrukcji ma numer '+ss[0]['strip']+'. Zachowano wynik sprzed oceny.'
 elif bad:msg='Do sprawdzenia według nadruku    '+',   '.join(bad)
 elif int(r['inversions']):msg='Odwróconą kolejność wykryto między paskami rozdzielonymi przez nierozstrzygnięte połączenia.'
 elif status=='partial':msg='W rozpoznanej części nie wykryto rozbieżności. Szare połączenia wymagają niezależnej kontroli.'
 else:msg='Położenie nadruku wspiera wszystkie sąsiedztwa. Pionowe przesunięcia wierszy wymagają osobnej oceny.'
 p(35,828,msg,957,11.4)
 C.showPage()
whole={key(s):s for s in read('whole.csv')}
cyclic=set()
for r in pages:
 o=[int(s['strip']) for s in strips if key(s)==key(r)]
 k=o.index(1)
 if k and o[k:]+o[:k]==sorted(o):cyclic.add(key(r))
assert len(cyclic)==8 and res['all']['consistent']==1910
C.bookmarkPage('summary');C.addOutlineEntry('Wyniki','summary',0)
head(1,'17.12.2026    /    v0.9.8')
t(35,87,'Co udało się odtworzyć z prawdziwych pasków?',30,'B',navy)
p(35,122,'Porównaliśmy rekonstrukcje 120 dokumentów z ich oryginałami. Każdą stronę składaliśmy osobno, ze znaną orientacją pasków. Oryginały otworzyliśmy po zapisaniu kolejności i obrazów wszystkich rekonstrukcji.',947,15)
for i,(val,label,why,col) in enumerate([('25','Zgodne wszystkie styki','Nadruk wspiera pełną kolejność.',teal),('7','Wykryta rozbieżność','Odstęp lub kolejność wymaga kontroli.',red),('88','Bez pełnego rozstrzygnięcia','W tym 14 stron bez oceny styków.',amber)]):
 x=35+i*324
 box(x,173,312,110,lite);box(x,173,312,4,col)
 t(x+15,222,val,32,'B',col);t(x+15,248,label,14,'B',navy);t(x+15,268,why,11.8,'R',gray)
t(35,323,'Dwa sposoby sprawdzania kolejności',19,'B',navy)
p(35,350,'Numeracja plików potwierdza pełną kolejność na 104 stronach. Dodatkowo szukaliśmy nadruku z wnętrza każdego paska na oryginale. W ten sposób zlokalizowaliśmy 2121 z 2799 pasków. Słaby lub powtarzalny nadruk utrudnia rozstrzygnięcie.',950,13.2)
table=[['Materiał','Strony','Kolejność wg indeksu','Zgodne styki','Rozbieżne','Bez oceny','Wszystkie styki'],['D2   S-ISRI-OCR','20','19 / 20','438','9','40','487'],['D3   S-CDIP','100','85 / 100','1472','5','715','2192'],['Łącznie','120','104 / 120','1910','14','755','2679']]
for i,row in enumerate(table):
 y=413+i*34
 if i==0 or i==3:box(35,y-21,960,31,navy if not i else mint)
 for j,(x,s) in enumerate(zip([46,252,472,605,733,839,979],row)):
  t(x,y,s,11.9 if not i else 13,'B' if not i or i==3 else 'R',white if not i else navy,'r' if j else 'l')
p(35,556,'Liczby styków opisują sąsiedztwo pasków w poziomie. Nawet przy pełnej zgodności pionowe przesunięcia wierszy i zachodzenie brzegów mogą utrudniać odczyt znaków. Obrazy w atlasie pokazują te niedoskonałości.',952,13)
box(35,600,960,1,line)
t(35,635,'Dlaczego 19 z 20 styków może mylić?',16,'B',navy)
p(35,665,'Na D3/D035 paski 15–21 trafiły przed paski 1–14. Tylko jedno połączenie jest błędne, lecz prawa część dokumentu znalazła się po lewej. Przesunięty początek wyjaśnia 8 z 16 różnic względem numeracji w całym zbiorze.',448,13)
t(35,763,'Otwórz D3/D035   →',13,'B',teal);link(34,741,185,31,'D3_D035')
t(529,635,'Kiedy numeracja budzi wątpliwości?',16,'B',navy)
p(529,665,'Na D3/D049 nadruk wskazuje kolejność 19 → 21 → 20 → 22. Trzy połączenia sprzeczne z numeracją są zgodne z oryginałem. Cztery inne połączenia na tej stronie pozostały bez oceny. Nie zmienialiśmy klucza.',450,13)
t(529,763,'Otwórz D3/D049   →',13,'B',teal);link(529,741,190,31,'D3_D049')
box(35,793,960,43,mint); t(50,820,'Przejdź do indeksu 120 porównań   →',14,'B',teal);link(35,793,960,43,'index')
C.showPage()
C.bookmarkPage('index');C.addOutlineEntry('Indeks porównań','index',0)
head(2,'INDEKS     /     120 DOKUMENTÓW')
t(35,77,'Wybierz dokument',27,'B',navy)
t(995,74,'Każdy numer prowadzi do porównania obu obrazów.',13,'R',gray,'r')
for x,state,txt in [(35,'consistent','25  •  pełna zgodność styków'),(312,'conflict','7  •  rozbieżność'),(503,'partial','74  •  ocena częściowa'),(735,'unknown','14  •  brak oceny styków')]:
 box(x,103,13,13,colors[state]);t(x+21,114,txt,12,'B',navy)
for g,offset,title in [('D2',154,'D2    /    S-ISRI-OCR     •     20 stron'),('D3',268,'D3    /    S-CDIP     •     100 stron')]:
 t(35,offset,title,14,'B',navy)
 for i,r in enumerate(a for a in pages if a['group']==g):
  x=35+(i%10)*96.5;y=offset+14+(i//10)*34
  c=colors[r['image'] if int(r['located'])>0 else 'unknown']
  box(x,y,91,29,lite); box(x,y,5,29,c)
  t(x+47,y+20,r['doc'],12,'B',navy,'c')
  link(x,y,91,29,key(r))
box(35,637,960,1,line)
t(35,672,'Jak czytać zestawienia',16,'B',navy)
p(35,699,'Numery pod rekonstrukcją pokazują kolejność pasków. Pionowa czerwona kreska wskazuje odstępstwo od numeracji plików. Pozioma linia pomiędzy paskami pokazuje wynik porównania z oryginałem. Zielona oznacza zgodność, czerwona rozbieżność, a szara brak rozstrzygnięcia.',445,12.7)
t(35,823,'Otwórz D2/D001   →   dziewięć rozbieżności',12,'B',teal);link(35,802,365,31,'D2_D001')
t(529,672,'Pokrycie nadruku na całej stronie',16,'B',navy)
p(529,699,'Pierwszy odsetek mówi, ile ciemnych pikseli oryginału ma bliski odpowiednik w rekonstrukcji. Drugi mierzy zgodność w drugą stronę. Po wspólnym wyrównaniu wystarczą 4 piksele odległości przy wysokości strony 1400 pikseli. Gęsty druk może zawyżać wynik. To przybliżona miara geometrii.',452,12.7)
t(529,823,'Mediany dla 120 stron     74,69%    /    78,64%',12,'B',navy)
C.showPage()
for n,r in enumerate(pages,3):
 if r['doc']=='D001':C.addOutlineEntry(r['group'],key(r),0)
 page(n,r)
C.save()
