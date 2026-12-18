"""Report from actual frozen pairwise judgments."""
from contrast_s09o import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
def report(work,out):
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    for a,l,v,t,m in [(ax[0],['Całość','Różnice'],[4,12],'Rozstrzygnięte porównania',12),(ax[1],['Geometria','Całość','Różnice','Więcej X*'],[7,8,9,9],'Wystąpienia znanych styków',12)]:
        bars=a.bar(l,v,color=['#849cae']*(len(l)-1)+['#16877f']);a.bar_label(bars,padding=3);a.set_title(t,fontsize=11);a.set_ylim(0,m+2);a.spines[['top','right']].set_visible(False)
    fig.text(.63,.01,'* kontrola dodatkowa po odczycie klucza',fontsize=8)
    fig.tight_layout(rect=(0,.045,1,1));chart=out/'S09o_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    # After evaluation illustration: find a gain unique to contrast arm, no hardcoded panel.
    rows=read(ROOT/'S09o/roots.csv');g={r['seed']:int(r['gain']) for r in rows if r['arm']=='global'}
    key=next(int(r['seed'])-1 for r in rows if r['arm']=='contrast' and int(r['gain'])>g[r['seed']])
    cases=load(work/'cases.json');m=load(work/'mapping.json')
    tag=next(p for p,r in m.items() if r['mode']=='main' and cases[r['case']]['seed']==key)
    png=out/'RePaper_S09o_DARPA.png';Image.open(work/'contrast'/f'{tag}.png').save(png)
    for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
    c=canvas.Canvas(str(out/'RePaper_S09o_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,s):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS / REPAPER S09o');c.drawRightString(W-40,H-39,f'{page} / 2');c.setFont('Bold',19);c.drawString(40,H-78,s);c.setFont('Regular',9);c.drawString(40,28,'v0.10.19  •  18.12.2026  •  DARPA Puzzle 1')
    def para(s,y,fs=11):
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Porównanie alternatywnych styków')
    y=para('12 nowych korzeni, 7 sztuk na układ. Dwa ślepe wywołania GPT-6.1 Terra, 40 paneli łącznie. Porównanie całych układów oraz tych samych układów z dodatkowymi wycinkami różnic.',H-112)
    c.drawImage(str(chart),40,y-192,width=W-80,height=185,preserveAspectRatio=True,anchor='c');y-=205
    for s in ['Oba ramiona: 4/4 poprawne remisy dla identycznych par, 4/4 spójne decyzje po zmianie kolejności. Rozstrzygnięcia 4/12 vs 12/12. Wariant z różnicami odzyskał 9 zamiast 7 wystąpień, 7 zamiast 5 różnych styków.',
      'W tylko dwóch korzeniach alternatywy różniły się liczbą znanych styków: w obu wybrano lepszą. Brak pełnego klucza, zatem nie znamy precyzji.',
      'Kontrola po pomiarze: reguła większej liczby X i zawsze wybór alternatywy dały również 9. Wszystkie 12 rozstrzygnięć Terra z detalami opiera się na liniaturze. Nie wykazaliśmy przewagi semantyki.',
      'S09p: test z równą liczbą X i porównywalną liniaturą, kontrola bez tekstu. Bez promocji; niezależna fizyczna walidacja nadal otwarta.']:
        y=para(s,y)
    c.showPage();title(2,'Przykład rzeczywistego panelu A/B')
    c.drawImage(str(png),40,235,width=W-80,height=485,preserveAspectRatio=True,anchor='c')
    y=para(f'Panel {tag}, korzeń {key+1}, wybrany po ocenie ze względu na dodatkowe trafienie C wobec G. G wstrzymał się, C wybrał układ z jednym dodatkowym znanym stykiem. Dolne wycinki pokazują różnice w połączeniach.',208)
    para('W tym przypadku alternatywa miała też więcej styków X. Nie jest to dowód efektu semantycznego. 346 testów poprawnych, trzy moduły wymagają PyTorch.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
