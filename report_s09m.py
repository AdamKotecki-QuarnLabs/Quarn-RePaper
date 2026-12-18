"""Plots and visual example from frozen S09m outputs."""
from beam_s09m import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
def report(folder,work,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=read(ROOT/'S09m/metrics.csv');labels=[r['arm'] for r in stats]
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    for a,key,title in [(ax[0],'known_instances','Wystąpienia znanych styków'),(ax[1],'known_distinct','Różne znane styki')]:
        bars=a.bar(labels,[int(r[key]) for r in stats],color=['#16877f' if r['arm']=='H' else '#849cae' for r in stats])
        a.bar_label(bars,padding=3,fontsize=10);a.set_title(title,fontsize=11);a.set_ylim(0,80 if key=='known_instances' else 13);a.spines[['top','right']].set_visible(False)
    fig.tight_layout();chart=out/'S09m_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    # Example selected without using the reference: greatest gain in horizontal contacts for H vs B.
    b=Search(images(folder),read(ROOT/'S09i/joint.csv'),0)
    data={a:load(work/f'{a}.json') for a in ('B','H','RH')}
    def nx(r):return sum(c[2]=='X' for c in b.contacts(tuple(tuple(x) for x in r['history'][-1][0]['state'])))
    k=max(range(len(data['B'])),key=lambda i:(nx(data['H'][i])-nx(data['B'][i]),-i))
    fig,axs=plt.subplots(1,3,figsize=(11,6.6))
    for a,arm,name in zip(axs,('B','H','RH'),('B · top 3','H · wiersze','RH · wiersze + cofanie')):
        r=data[arm][k];im=b.render(r['history'][-1][0]['state'],work/'_render.png');a.imshow(im);a.axis('off');a.set_title(name+f'\n{nx(r)} styki poziome',fontsize=12)
    fig.suptitle(f'S09m | Kontekst z rzeczywistych skanów DARPA · korzeń {k+1}',fontsize=15,y=.96)
    fig.text(.5,.025,'Ilustracja wybrana według przyrostu liczby poziomych styków H względem B. Układy niezweryfikowane.',ha='center',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,.9));png=out/'RePaper_S09m_DARPA.png';fig.savefig(png,dpi=170);plt.close(fig)
    for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
    c=canvas.Canvas(str(out/'RePaper_S09m_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,s):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS / REPAPER S09m');c.drawRightString(W-40,H-39,f'{page} / 2');c.setFont('Bold',19);c.drawString(40,H-78,s);c.setFont('Regular',9);c.drawString(40,28,'v0.10.17  •  18.12.2026  •  DARPA Puzzle 1')
    def para(s,y,fs=11):
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Naprawa układów i ciągłość wierszy')
    y=para('Siedem wariantów, 189 korzeni, maksymalnie 5 ścinków. B: top3; W: top6; H: premia poziomych styków; R: cofanie; P: pula 10; RH i PRH: kombinacje.',H-112)
    c.drawImage(str(chart),40,y-195,width=W-80,height=185,preserveAspectRatio=True,anchor='c');y-=205
    for s in ['RH daje 67 zamiast 46 wystąpień, ale tylko 8 zamiast 10 różnych znanych styków. Powtarzanie tych samych styków zwiększa liczbę wystąpień bez zwiększenia pokrycia.',
      'H: 12 zamiast 11 różnych styków w całej top3, 327 zamiast 189 poziomych styków ogółem; 7 zamiast 47 układów bez kierunku poziomego. Koszt ocen rośnie o 2,2%.',
      'R: 5103 ślady napraw, 63 wybrane nowe ruchy w 46 korzeniach. RH: 54 w 38. W nie kontroluje dokładnie kosztu RH. Rozszerzenie puli 5→10 nie poprawia miar końcowych.',
      'Nie znamy pełnego klucza DARPA, więc nie mierzymy precyzji. H nie jest semantyką, Terra nie była ponownie odpytywana. Nie promujemy wariantu.']:
        y=para(s,y)
    c.showPage();title(2,'Więcej kontekstu dla oceny Terra')
    c.drawImage(str(png),40,350,width=W-80,height=370,preserveAspectRatio=True,anchor='c')
    y=para('Obrazy pokazują wyłącznie piksele skanów, bez generowania liter. Przykład wybrany wg wzrostu liczby styków poziomych, nie wg trafności. Same układy pozostają hipotezami.',325)
    y=para('S09n: H i RH, 5–10 fragmentów, do sześciu hipotez na rundę, ślepa ocena Terra i utrzymanie top3 z możliwością cofania. Kontrole bez modelu, koszt i różnorodność osobno.',y)
    para('Nadal potrzebny niezależny fizyczny zbiór cięcia krzyżowego z pełnym kluczem. Pięć nowych testów zaliczonych; 338 poprawnych w regresji, trzy moduły wymagają PyTorch.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
