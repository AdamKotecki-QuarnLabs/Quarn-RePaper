"""Visualize frozen outputs from the real-scans beam pilot."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from beam_s09l import engine,load
from edges_s09a import read
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
OUT=Path(__file__).parent/'docs/S09l'
def report(folder,work,out):
    b=engine(folder);out.mkdir(exist_ok=True,parents=True)
    stats=read(OUT/'metrics.csv')
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    for a,items,labels,ylabel in [(ax[0],stats[:2],['Top 1','Top 3'],'Wystąpienia znanych styków (189 korzeni)'),(ax[1],stats[2:],['Geo 1','Terra 1','Geo 3','Terra 3'],'Wystąpienia znanych styków (6 korzeni)')]:
        bars=a.bar(labels,[int(r['known_instances']) for r in items],color=['#7494a7' if 'terra' not in r['mode'] else '#087e78' for r in items],width=.6)
        a.bar_label(bars,padding=3,fontsize=12)
        a.set_ylim(0,55 if a is ax[0] else 3);a.set_ylabel(ylabel,fontsize=10);a.spines[['top','right']].set_visible(False);a.grid(axis='y',alpha=.15)
        if a is ax[1]:a.set_yticks(range(4))
    fig.tight_layout();chart=out/'S09l_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    # Choose example only after evaluation, illustrates recovered contact 14-23 at seed 40.
    fig,axs=plt.subplots(3,4,figsize=(10,9))
    for col,k in enumerate(range(2,6)):
        rows=load(work/f'chosen{k}.json')['39:3']
        for ri,a in enumerate(axs[:,col]):
            a.axis('off')
            if ri>=len(rows):continue
            r=rows[ri];im=b.render(r['state'],work/'_report.png')
            a.imshow(im);a.set_title(f'S={r["judge"]}  |  G={r["score"]:.2f}',fontsize=9)
            if ri==0:a.text(.5,1.22,f'{k} ścinków',transform=a.transAxes,ha='center',fontsize=12,weight='bold',color='#142e44')
    fig.suptitle('S09l | Terra utrzymuje trzy konkurencyjne układy',fontsize=16,y=.98)
    fig.text(.5,.015,'Korzeń 40, przykład wybrany po ocenie. S: ocena Terra 0–3, G: ocena geometryczna. Hipotezy, nie rekonstrukcja.',ha='center',fontsize=9,color='#455e70')
    fig.tight_layout(rect=(0,.045,1,.91));png=out/'RePaper_S09l_petla.png';fig.savefig(png,dpi=160);plt.close(fig)
    for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    c=canvas.Canvas(str(out/'RePaper_S09l_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,header):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS  /  REPAPER  S09l');c.drawRightString(W-40,H-39,f'{page} / 2')
        c.setFont('Bold',19);c.drawString(40,H-78,header)
        c.setFont('Regular',9);c.drawString(40,28,'v0.10.16  •  18.12.2026  •  DARPA Puzzle 1, materiał rozwojowy')
    def para(s,y,fs=11):
        from reportlab.lib.utils import simpleSplit
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Trzy hipotezy i ślepy sędzia Terra')
    y=para('Od 1 do 5 ścinków w czterech rozszerzeniach. 189 korzeni geometrycznych, 6 korzeni w pilotażu Terra. 286 ocen obrazów, bez dostępu do klucza.',H-112)
    c.drawImage(str(chart),40,y-194,width=W-80,height=185,preserveAspectRatio=True,anchor='c');y-=210
    for s in ['Top 3: 46 zamiast 41 wystąpień znanych styków, 10 zamiast 9 różnych styków. Styki mogą powtarzać się w układach różnych korzeni.',
              'Terra w top 3 przywróciła jeden styk względem geometrycznej wiązki, ale nie przewyższyła top 1 (2/24 kontaktów). Tylko dwa przypadki wyraźnej ciągłości w 286 ocenach, oba tej samej hipotezy.',
              'Wartości nie są precyzją: DARPA ma przybliżony i niepełny klucz. Niezidentyfikowane styki nie oznaczają błędu. Terra ocenia też wizualną ciągłość, nie tylko semantykę.',
              'Decyzja: pętla jest użytecznym prototypem, S09i pozostaje punktem odniesienia. Potrzeba prób z pełnym kluczem, zamian i cofania decyzji.']:
        y=para(s,y)
    c.showPage();title(2,'Konkurencyjne układy w czterech krokach')
    c.drawImage(str(png),40,235,width=W-80,height=480,preserveAspectRatio=True,anchor='c')
    y=para('Zachowujemy trzy różne układy, nie tylko jeden. W każdej rundzie Terra widzi wyłącznie obrazy. Ilustracja nie przedstawia zweryfikowanej rekonstrukcji; używa tylko rzeczywistych skanów.',215)
    para('Następny krok: zamiany i usuwanie ścinków, cofanie decyzji oraz kontrola puli kandydatów. Niezależny fizyczny test S10 nadal otwarty.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
