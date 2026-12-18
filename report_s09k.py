"""Generate PDF and visual witness examples, not verified reconstructions."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from context_s09e import images
from edges_s09a import read
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
OUT=Path(__file__).parent/'docs/S09k'
def report(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=read(OUT/'metrics.csv'); imgs=images(folder)
    fig,ax=plt.subplots(figsize=(10,3.8))
    x=range(4)
    bars=ax.bar(x,[int(r['long_directions']) for r in stats],color=['#7494a7','#087e78','#7494a7','#9D6B50'],width=.58)
    ax.bar_label(bars,padding=3,fontsize=12)
    ax.set_xticks(list(x),['S09i','S09k\ngeometria','Bez\ngeometrii','Permutacja'])
    ax.set_ylim(0,30);ax.set_ylabel('Trafienia na 78 kierunków');ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.15)
    fig.tight_layout();chart=out/'S09k_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    rows=read(OUT/'witness_audit.csv');fig,axs=plt.subplots(1,2,figsize=(8,8))
    for a,(i,j) in zip(axs,[(48,95),(304,48)]):
        w=next(r for r in rows if int(r['i'])==i and int(r['j'])==j)
        ids=[int(w[k]) for k in ('i','j','k','l')]
        x,y,c,d=(int(w[k]) for k in ('x','y','cy','dy_pos'))
        coords=[(0,0),(x,y),(0,c),(x,d)]
        a.set_facecolor('#142e44')
        for n,(xx,yy) in zip(ids,coords):
            im=imgs[n][:,:,[2,1,0,3]]
            a.imshow(im,extent=(xx,xx+97,yy+len(im),yy),interpolation='nearest')
            a.text(xx+48,yy+len(im)/2,str(n//2+1),ha='center',va='center',color='white',fontsize=12,weight='bold',bbox=dict(facecolor='#142e44',alpha=.82,pad=3))
        a.set_xlim(-4,x+101);a.set_ylim(max(yy+len(imgs[n]) for n,(xx,yy) in zip(ids,coords))+4,min(0,y)-4);a.set_aspect('equal')
        a.set_xticks([]);a.set_yticks([])
        a.set_title(f'Styk {i//2+1}–{j//2+1}\nZnane styki: {w["known_edges"]}/4\nBłąd zamknięcia: {w["dx"]}, {w["dy"]} px',fontsize=11)
    fig.suptitle('S09k | Hipotezy układu czterech ścinków',fontsize=15,y=.96)
    fig.text(.5,.025,'To propozycje kontekstu, nie zweryfikowane rekonstrukcje. Bez generowania pikseli.',ha='center',fontsize=10,color='#455e70')
    fig.tight_layout(rect=(0,.05,1,.92));png=out/'RePaper_S09k_DARPA.png';fig.savefig(png,dpi=160);plt.close(fig)
    for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
    c=canvas.Canvas(str(out/'RePaper_S09k_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,header):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS  /  REPAPER  S09k');c.drawRightString(W-40,H-39,f'{page} / 2')
        c.setFont('Bold',19);c.drawString(40,H-78,header)
        c.setFont('Regular',9);c.drawString(40,28,'v0.10.15  •  18.12.2026  •  DARPA Puzzle 1, materiał rozwojowy')
    def para(s,y,fs=11):
        from reportlab.lib.utils import simpleSplit
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Czy kontekst pomaga wybrać sąsiada?')
    y=para('189 fizycznych ścinków, 8 558 długich hipotez i 14 635 czwórek. Maksymalnie pięć różnych numerów na ścinek. Krótkie styki zachowane z S09i.',H-112)
    c.drawImage(str(chart),40,y-200,width=W-80,height=195,preserveAspectRatio=True,anchor='c');y-=218
    for s in ['Wynik: 25/78 kierunków wobec 23/78 w S09i. Nadal 13/39 różnych długich par. Obustronnie potwierdzono 12 zamiast 10. Dwa nowe kierunki dotyczą tego samego ścinka (25).',
              'Kontrola bez geometrii uzyskała te same dwa trafienia. Nie dowiedziono korzyści z domykania czwórek. Jedna permutacja dała 21/78 i 12/39 par; nie jest to test istotności.',
              'Z 2 346 domkniętych układów 315 odrzucono z powodu nakładania (13,4%). Kontrola oparta na przedziałach zajętości maski, nie dokładnym pomiarze każdego piksela.',
              'Decyzja: pozostawiamy S09i. Potrzebny niezależny zestaw z pełnym kluczem, aby ocenić błędne układy. Nie łączymy automatycznie.']:
        y=para(s,y)
    c.showPage();title(2,'Dwa trafienia, nie dwie rekonstrukcje')
    c.drawImage(str(png),40,210,width=W-80,height=510,preserveAspectRatio=True,anchor='c')
    y=para('Układy pokazują rzeczywiste piksele i pozycje wyliczone z trzech styków. Numery to identyfikatory ścinków. Spośród 1 712 najlepszych świadków żaden nie ma czterech potwierdzonych krawędzi w dostępnym niepełnym kluczu.',190)
    para('S09l: bez dalszego strojenia na DARPA. Pozyskać fizyczne cięcia krzyżowe z kompletnym kluczem i sprawdzić korzyść oraz liczbę błędnych kontekstów.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
