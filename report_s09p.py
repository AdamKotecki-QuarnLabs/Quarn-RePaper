"""Report from frozen matched-contrast experiment."""
from matched_s09p import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
def report(work,out):
    r=read(ROOT/'S09p/metrics.csv')
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    labels=['Ranga','Faza','Losowo','Pełny','Kontrola']
    for a,key,title in [(ax[0],'picked','Wystąpienia znanych styków'),(ax[1],'picked_distinct','Różne znane styki')]:
        bars=a.bar(labels,[int(x[key]) for x in r],color=['#849cae']*3+['#16877f','#849cae'])
        a.bar_label(bars,padding=3);a.set_title(title,fontsize=11);a.set_ylim(0,14 if key=='picked' else 11);a.spines[['top','right']].set_visible(False)
    fig.tight_layout();chart=out/'S09p_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    # Select after evaluation: first root with higher hits full vs masked.
    roots=read(ROOT/'S09p/roots.csv');k=next(int(r['seed'])-1 for r in roots if int(r['full_known'])>int(r['masked_known']))
    cases=load(work/'cases.json');m=load(work/'mapping.json')
    tag=next(p for p,r in m.items() if r['mode']=='main' and cases[r['case']]['seed']==k)
    a=Image.open(work/'full'/f'{tag}.png');b=Image.open(work/'masked'/f'{tag}.png')
    # Both original detail bands, no alteration of positions or pixels except crop.
    a=a.crop((0,625,a.width,a.height));b=b.crop((0,625,b.width,b.height))
    png=out/'RePaper_S09p_DARPA.png';im=Image.new('RGB',(1520,1530),'white');d=ImageDraw.Draw(im);font=ImageFont.truetype(FONT,24)
    d.text((12,8),'ORIGINAL SCANS',font=font,fill='#142e44');im.paste(a,(0,40))
    d.text((12,775),'CONTROL: MASK + ESTIMATED RULING',font=font,fill='#142e44');im.paste(b,(0,805));im.save(png)
    for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
    c=canvas.Canvas(str(out/'RePaper_S09p_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,s):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS / REPAPER S09p');c.drawRightString(W-40,H-39,f'{page} / 2');c.setFont('Bold',19);c.drawString(40,H-78,s);c.setFont('Regular',9);c.drawString(40,28,'v0.10.20  •  18.12.2026  •  DARPA Puzzle 1')
    def para(s,y,fs=11):
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Pismo, liniatura i obrys')
    y=para('16 nowych korzeni, 48 ocen Terra z kontrolami. Identyczna liczba X/Y, jeden różniący się styk X, różnica błędu fazy linii do 5 px i pismo po obu stronach.',H-112)
    c.drawImage(str(chart),40,y-192,width=W-80,height=185,preserveAspectRatio=True,anchor='c');y-=205
    for s in ['Pełny obraz: 12 wystąpień, 9 różnych styków. Kontrola: 11 i 8. Faza i zamrożony wybór losowy także 12 wystąpień. Oczekiwanie wyboru 50/50 wynosi 11.',
      'Tylko dwa korzenie różnią się liczbą znanych styków. Pełny obraz 2/2, kontrola 1/2. Oba ramiona: 4/4 poprawne remisy na identycznych i 4/4 zgodności po zamianie etykiet.',
      'Pełny: 16/16 rozstrzygnięć, 13 uzasadnień kreską i 3 liniaturą; żadne słowem. Kontrola: 12/16, 6 liniaturą i 6 obrysem. Kontrola nie zachowuje faktury i lokalnego kształtu linii.',
      'Nie wykazano odrębnej przewagi semantyki. S09q: kontrolowany test na skanach cyfrowo pociętych z pełnym kluczem; lokalne kreski vs szerszy kontekst słów. Bez promocji.']:
        y=para(s,y)
    c.showPage();title(2,'Powiększenie tego samego panelu')
    c.drawImage(str(png),40,235,width=W-80,height=485,preserveAspectRatio=True,anchor='c')
    y=para(f'Panel {tag}, korzeń {k+1}, wybrany po pomiarze jako przykład różnicy wyniku F/M. Pokazano tylko dolne wycinki dwóch oryginalnych paneli. Kontrola syntetyczna to maska i oszacowana faza linii, nie produkt rekonstrukcji.',207)
    para('350 testów poprawnych, trzy moduły wymagają PyTorch. Brak pełnego niezależnego klucza fizycznego.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
