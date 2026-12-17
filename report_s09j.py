"""Generate data-driven report and comparison of actual physical scan crops."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from evidence_s09h import crop
from context_s09e import images
from edges_s09a import read
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
OUT=Path(__file__).parent/'docs/S09j'
def report(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=read(OUT/'metrics.csv')
    detail=read(OUT/'directions.csv'); imgs=images(folder)
    fig,ax=plt.subplots(figsize=(11,4.4))
    x=range(len(stats)); names=['S09e','S09i','Stały pion\nbez linii','Nowy pion\nbez linii','Sam obrys','Nowy pion\nz liniami']
    ax.bar([i-.18 for i in x],[int(r['aligned_pairs']) for r in stats],.36,color='#7494a7',label='Poprawny pion (z 39)')
    ax.bar([i+.18 for i in x],[int(r['pairs']) for r in stats],.36,color='#087e78',label='Trafienia w piątce (z 39)')
    for b in ax.containers:ax.bar_label(b,padding=2,fontsize=11)
    ax.set_xticks(list(x),names);ax.set_ylim(0,42);ax.set_yticks(range(0,41,10));ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15);ax.legend(loc='upper left',ncol=2,frameon=False)
    fig.tight_layout(); chart=out/'chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    fig,ax=plt.subplots(2,3,figsize=(10,8))
    for k,(src,dst) in enumerate([(97,78),(155,79)]):
        for j,mode in enumerate(('S09i','joint_no_line','joint_with_line')):
            r=next(r for r in detail if r['src']==str(src) and r['dst']==str(dst) and r['mode']==mode)
            i=(src-1)*2+int(r['side']=='L'); l=(dst-1)*2+(i%2^int(r['turn']))
            a=ax[k,j];a.imshow(crop(imgs[i],imgs[l],int(r['lag'])));a.axis('off')
            label=['S09i','S09j bez liniatury','S09j z liniaturą'][j]
            a.set_title(f'{src} → {dst} | {label}\npion: {r["lag"]} px, błąd: {r["error"]} px ilustracji',fontsize=10,color='#142e44')
    fig.suptitle('S09j | Dwie naprawy pionu, nadal poza poprawną piątką',fontsize=16,y=.98)
    fig.tight_layout(rect=(0,0,1,.95));png=out/'RePaper_S09j_DARPA.png';fig.savefig(png,dpi=150);plt.close(fig)
    for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    c=canvas.Canvas(str(out/'RePaper_S09j_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,header):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS  /  REPAPER  S09j');c.drawRightString(W-40,H-39,f'{page} / 2')
        c.setFont('Bold',19);c.drawString(40,H-78,header)
        c.setFont('Regular',9);c.drawString(40,28,'v0.10.14  •  17.12.2026  •  DARPA Puzzle 1, materiał rozwojowy')
    def para(s,y,fs=11):
        from reportlab.lib.utils import simpleSplit
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80): c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Czy obrys zastąpi liniaturę?')
    y=para('189 fizycznych ścinków, 378 orientacji, 124 608 dopuszczonych hipotez. Dla każdej wybieramy pion w zakresie ±340 px. Maksymalnie pięć różnych sąsiadów na ścinek.',H-112)
    c.drawImage(str(chart),40,y-210,width=W-80,height=205,preserveAspectRatio=True,anchor='c');y-=230
    y=para('Bez jawnego pomiaru liniatury: 30/39 par dobrze wyrównanych, ale tylko 6/39 odnalezionych z właściwym ustawieniem w piątce (11/78 kierunków). Stały pion bez linii dawał 5/39.',y)
    y=para('Z liniaturą: 35/39 poprawnych przesunięć wobec 33/39 w S09i. Nadal te same 13/39 par oraz 23/78 kierunków. Przy ostrzejszej tolerancji 3 px ilustracji spadek z 19 do 17 kierunków.',y)
    y=para('Decyzja: pozostawiamy S09i. Główna bariera to wybór sąsiada spośród wszystkich ścinków, nie sam pion. Krótkie boki nadal wykorzystują poprzedni pomiar linii.',y)
    y=para('Ograniczenie: klucz jest niepełny i pochodzi z ilustracji wtórnej rekonstrukcji. Wariant bez liniatury w funkcji oceny nadal widzi ślady linii na papierze. To nie jest pomiar na gładkim papierze.',y)
    c.showPage();title(2,'Pion poprawiony, wybór bez zmian')
    c.drawImage(str(png),40,240,width=W-80,height=490,preserveAspectRatio=True,anchor='c')
    y=para('Przykłady wybrane po ocenie. Pokazujemy wspólny fragment skanów po dosunięciu masek. Nie uzupełniamy szczelin. Obie pary odzyskały poprawny pion w wariancie z liniaturą, nadal bez poprawnego trafienia w końcowej piątce.',218)
    para('S09k: sprawdzimy zgodność kilku połączeń w małych układach 2D bez wykorzystania klucza podczas wyboru. Niezależna walidacja fizyczna S10 pozostaje otwarta.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
