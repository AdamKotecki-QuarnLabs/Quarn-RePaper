"""Report from actual frozen judgments."""
from beam_s09n import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
def report(folder,work,out):
    stats=read(ROOT/'S09n/metrics.csv')
    fig,ax=plt.subplots(1,2,figsize=(10,3.8))
    for arm in ARMS:
        r=[x for x in stats if x['arm']==arm]
        ax[0].plot(STAGES,[int(x['beam_distinct']) for x in r],label=arm,marker='o',linestyle='--' if arm.endswith('T') else '-')
    ax[0].set_xticks(STAGES);ax[0].set_yticks([0,1,2,3]);ax[0].set_ylim(-.1,3.1)
    ax[0].set_title('Różne znane styki w top 3');ax[0].set_xlabel('Liczba ścinków');ax[0].legend(fontsize=9)
    bars=ax[1].bar([str(n) for n in STAGES],[sum(len(set(r['judge'] for r in rs))==1 for rs in load(work/f'audit{n}.json').values()) for n in STAGES],color='#16877f')
    ax[1].bar_label(bars,padding=3);ax[1].set_ylim(0,9);ax[1].set_title('Panele bez rozróżnienia przez Terra');ax[1].set_xlabel('Liczba ścinków');ax[1].set_ylabel('Spośród 8 paneli')
    for a in ax:a.spines[['top','right']].set_visible(False)
    fig.tight_layout();chart=out/'S09n_chart.png';fig.savefig(chart,dpi=180);plt.close(fig)
    # First panel of frozen final round, deliberately not chosen on correctness.
    selected=work/'blind/R10_01.png';im=Image.open(selected)
    png=out/'RePaper_S09n_DARPA.png';im.save(png)
    for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
    c=canvas.Canvas(str(out/'RePaper_S09n_wyniki.pdf'),pagesize=A4);W,H=A4
    def title(page,s):
        c.setFillColor('#142e44');c.setFont('Bold',10);c.drawString(40,H-39,'QUARNLABS / REPAPER S09n');c.drawRightString(W-40,H-39,f'{page} / 2');c.setFont('Bold',19);c.drawString(40,H-78,s);c.setFont('Regular',9);c.drawString(40,28,'v0.10.18  •  18.12.2026  •  DARPA Puzzle 1')
    def para(s,y,fs=11):
        c.setFont('Regular',fs);c.setFillColor('#142e44')
        for line in simpleSplit(s,'Regular',fs,W-80):c.drawString(40,y,line);y-=fs*1.45
        return y-9
    title(1,'Ślepa ocena układów do 10 ścinków')
    y=para('Cztery nowe korzenie, trzy rundy, 144 oceny rzeczywistego GPT-6.1 Terra. H: preferowanie wierszy; RH: cofanie; G: geometria; T: Terra.',H-112)
    c.drawImage(str(chart),40,y-194,width=W-80,height=185,preserveAspectRatio=True,anchor='c');y-=210
    for s in ['We wszystkich czterech ramionach końcowe top1 i top3 zawierają ten sam znany styk 111–131. Terra nie poprawiła wyniku. Nie oznacza to, że pozostałe styki są błędne: brak pełnego klucza.',
      'Na etapie 7 HG zachowuje 2 różne znane styki w top3, a HT tylko 1. Na etapie 10 każdy sędzia otrzymał sześć opcji; we wszystkich 8 panelach Terra przyznała identyczne oceny opcjom w danym panelu.',
      'Rozkład ocen: abstencja 2, sprzeczność 20, słabe wsparcie 43, wyraźne wsparcie 79. 76 różnych stanów w 144 ocenach (w ramach rund). Dwie rozbieżności dla powtórzonych stanów.',
      'Decyzja: bez promocji. S09o: ocena różniących się styków A/B/remis; pełny kontekst i powiększony wycinek, obie orientacje. Wymagana niezależna fizyczna walidacja.']:
        y=para(s,y)
    c.showPage();title(2,'Co widział sędzia w końcowej rundzie')
    c.drawImage(str(png),40,210,width=W-80,height=505,preserveAspectRatio=True,anchor='c')
    y=para('Panel R10_01: wszystkie sześć układów uzyskało ocenę 3. Zanonimizowane obrazy rzeczywistych skanów, bez numerów fragmentów, wyniku geometrii ani klucza. Przykład wybrany jako pierwszy panel rundy końcowej, nie jako największy sukces.',190)
    para('Wspólny rdzeń obrazu może maskować różnice. To hipoteza do zbadania. W regresji 342 poprawne testy, trzy moduły wymagają PyTorch.',y)
    c.showPage();c.save()
if __name__=='__main__':report(*map(Path,sys.argv[1:]))
