"""Visual checks on actual scan masks. No filling, no image export to git."""
from pathlib import Path
import numpy as np
from ends_s08l2 import OUT,parts,readrows
from context_s08l1 import jobs,panel
from contact_s08l1 import contact
import gzip,csv,sys
from PIL import Image

def span(a,b):
    common=a.any(0)&b.any(0)
    return int((len(a)-a[::-1].argmax(0)-b.argmax(0))[common].max())

def layout(row,imgs):
    a,b,c,d=[imgs[row[k]] for k in ('left','right','below_left','below_right')]
    m,n,p,q=[im[:,:,3]>0 for im in (a,b,c,d)]
    top,bot=int(row['top_lag']),int(row['lag'])
    down=max(span(m,p),top+span(n,q)-bot)
    y=np.array([0,top,down,down+bot])
    y-=y.min()
    h=max(i+len(s) for i,s in zip(y,(m,n,p,q)))
    l,r=np.zeros((2,h,97),bool)
    for i,arr,s in zip(y,(l,r,l,r),(m,n,p,q)):
        assert not (arr[i:i+len(s)]&s).any()
        arr[i:i+len(s)]|=s
    dx=span(l.T,r.T)
    img=np.full((h,97+dx,3),[34,54,74],dtype=np.uint8)
    used=np.zeros(img.shape[:2],bool)
    for x,i,v,s in zip((0,dx,0,dx),y,(a,b,c,d),(m,n,p,q)):
        assert not used[i:i+len(s),x:x+97][s].any()
        used[i:i+len(s),x:x+97][s]=True
        img[i:i+len(s),x:x+97][s]=v[s][:,2::-1]
    assert used.sum()==sum(z.sum() for z in (m,n,p,q))
    return Image.fromarray(img),down,dx

def figure(folder):
    imgs={k+s:a for k,v in parts(Path(folder)) for s,a in [('U',v),('D',v[::-1,::-1])]}
    opts=[r for r in readrows(OUT/'options.csv') if (r['left'],r['right'])==('R064U','R015U')]
    return [layout(r,imgs) for r in (next(r for r in opts if r['left_rank']==r['right_rank']=='1'),opts[0])]

def samples(source,raw,folder,docs):
    with gzip.open(OUT/'cases.csv.gz','rt') as f:
        keep={(r['doc'],r['window']):int(r['move']) for r in csv.DictReader(f)
              if r['height']=='224' and int(r['move'])>0 and (int(r['after'])<=1 or int(r['after'])>int(r['before']))}
    with gzip.open(OUT.parent/'S08l1/D2_audit.csv.gz','rt') as f:
        data=[r for r in csv.DictReader(f) if (r['doc'],r['window']) in keep]
    for j in jobs(source,raw,folder):
        doc=j[3]['doc']
        if j[3]['group']!='D2' or doc not in docs:
            continue
        im,owner,ref=panel(*j[:-1])
        for r in data:
            if r['doc']!=doc:
                continue
            x,y,pos,i,dx,dy=map(lambda k:int(r[k]),('x','y','seam','window','left_x','left_y'))
            after,_,move=contact(im,owner,pos,y-96,y+128)
            assert move==keep[doc,str(i)]
            sl=slice(x-44,x+60)
            yield doc,i,move,np.hstack([im[y-14:y+46,sl],after[82:142,sl],ref[y+dy-14:y+dy+46,x+dx-44:x+dx+60]])

def report(folder,source,raw,windows,out):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics as fm
    from reportlab.pdfbase.ttfonts import TTFont
    for f,s in [('R','400Regular'),('B','700Bold')]:
        fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+s+'.ttf'))
    out=Path(out)
    c=Canvas(str(out/'RePaper_S08l2_raport.pdf'),pagesize=(990,1050))
    c.setTitle('RePaper   /   S08l.2   •   Ścinki krzyżowe i styki pasków')
    navy='#142E44';teal='#00695D';grey='#455E70';mint='#E7F5F1';white='#FFFFFF'
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor(col));c.rect(x,1050-y-h,w,h,fill=1,stroke=0)
    def t(x,y,s,n=21,b=False,col=navy):
        f='B' if b else 'R'
        assert fm.stringWidth(s,f,n)+x<970,(x,s,fm.stringWidth(s,f,n))
        c.setFillColor(HexColor(col));c.setFont(f,n);c.drawString(x,1050-y,s)
    def title(no,tag,s):
        rect(0,0,990,130,navy)
        t(38,42,'REPAPER     /     S08l.2      •      '+tag,17,True,'#9AE8CE')
        t(875,42,no+'  /  02',17,True,white)
        t(36,99,s,37,True,white)
    def lines(x,y,ss):
        for i,s in enumerate(ss):
            t(x,y+i*31,s,20)
    title('01','DARPA PUZZLE 1     /     PRÓBA 2D','Jak cztery ścinki pomagają wybrać sąsiada?')
    t(38,174,'Ten sam górny rząd i dwa sposoby doboru dolnych ścinków. Ciemne tło pokazuje luki.',21)
    for i,(pic,_,_) in enumerate(figure(folder)):
        x=38+184*i
        t(x,239,['Osobno','Wspólnie'][i],23,True,teal if i else navy)
        w,h=pic.size;s=.607
        t(x,277,'064   |   015',18,True,grey)
        c.drawImage(ImageReader(pic),x,1050-293-h*s,w*s,h*s)
        t(x,893,['077   |   080','156   |   091'][i],18,True,teal if i else navy)
    t(397,239,'1   Każda kolumna osobno',24,True)
    lines(397,282,['Pod 064 algorytm wybiera 077, a pod 015','wybiera 080. Oba ścinki zajęły pierwsze','miejsce w ocenie krótkich krawędzi.','Ich boczne krawędzie słabo do siebie pasują.'])
    t(397,445,'2   Sprawdzamy też dolną parę',24,True,teal)
    lines(397,488,['U góry znamy wzajemne przesunięcie.','Z długości ścinków szacujemy, na jakiej','wysokości powinno się spotkać pismo na dole.','To pozwala sprawdzić czwarty styk.'])
    rect(378,624,574,184,mint)
    t(397,665,'Z miejsc 5. i 2. na pierwsze jako para',23,True,teal)
    lines(397,706,['Wygrywają 156 i 091. Ich położenie zgadza się','z ilustracją w publikacji. Para 077 i 080 spada','na dziewiąte miejsce.'])
    t(397,854,'To jeden przykład wybrany po analizie wyników.',20,True)
    t(397,887,'Brakuje skanu strony sprzed zniszczenia.',20,True)
    rect(38,930,914,2,'#D6E4E6')
    t(38,966,'Źródło obrazu   •   DARPA Shredder Challenge, Puzzle 1. Obrót i przesunięcie bez wypełniania luk.',17,False,grey)
    t(38,997,'Kontrola   •   Zhang, Lai i Bächer, AAAI 2012, rys. 2. Położenie przybliżone na podstawie pisma.',17,False,grey)
    c.showPage()
    title('02','DEEPREC D2     /     KONTROLA NA ORYGINAŁACH','Ile daje samo dosunięcie pasków?')
    t(38,175,'Na 19 stronach średni błąd poziomego przesunięcia spadł z 2,60 do 2,18 piksela.',22,True)
    t(38,211,'Dla każdego miejsca przesuwaliśmy prawy pasek do pierwszego styku na odcinku 224 px.',20)
    rect(38,247,914,105,mint)
    for x,n,s in [(58,'3457','ocenionych miejsc'),(303,'660','popraw'),(516,'2','pogorszenia'),(736,'2795','bez zmiany')]:
        t(x,294,n,35,True,teal);t(x,330,s,19)
    for x,s in [(38,'S08i'),(351,'Po dosunięciu'),(664,'Oryginał')]:
        t(x,402,s,22,True)
    wanted=[('D015',285),('D012',71),('D003',7)]
    a={(d,i):(move,img) for d,i,move,img in samples(source,raw,windows,[k[0] for k in wanted]) if (d,i) in wanted}
    for j,k in enumerate(wanted):
        move,img=a[k]
        yy=422+j*171
        for i,p in enumerate(np.hsplit(img[6:54],3)):
            c.drawImage(ImageReader(Image.fromarray(p).resize((624,288),Image.Resampling.NEAREST)),38+i*313,1050-yy-126,273,126)
        t(38,yy+153,f'{k[0]} / {k[1]}     •     Dosunięcie o {move} px     •     Błąd '+['8 → 1 px','5 → 1 px','0 → 1 px'][j],18,True,teal if j<2 else '#944629')
    rect(38,942,914,2,'#D6E4E6')
    t(38,977,'Wybrane przykłady. Położenie na oryginale oszacowano niezależnie dla obu pasków.',18,False,grey)
    t(38,1008,'Wynik dotyczy lokalnej geometrii. Pominięto D002, na którym powstała metoda. Bez generowania.',17,False,grey)
    c.showPage();c.save()

if __name__=='__main__':
    report(*sys.argv[1:])
