"""Scientific comparison of real aligned pairs, chosen after the experiment."""
from rank_s09i import OUT, sys, Path, images
from evidence_s09h import crop, physical, read, Image, ImageDraw, ImageFont, FONT

def draw(folder,out):
    imgs=images(folder)
    sign,_,_=physical(read(OUT.parent/'S09c2/a_key.csv'))
    data={(int(r['src']),int(r['dst'])):r for r in read(OUT/'ranks.csv')}
    navy='#142E44';teal='#00695D';grey='#455E70';rust='#9D4327'
    page=Image.new('RGB',(1570,1050),'white')
    d=ImageDraw.Draw(page)
    def text(x,y,s,n,color=navy,anchor='lm'):
        d.text((x,y),s,font=ImageFont.truetype(FONT,n),anchor=anchor,fill=color)
    text(32,48,'RePaper   /   S09i     •     Cztery nowe pary wśród pięciu propozycji',39)
    text(32,110,'Fizyczne ścinki DARPA. Numery pod zdjęciami pokazują zmianę miejsca na liście dla danego boku.',25,grey)
    for k,(a,b) in enumerate([(7,157),(25,48),(59,49),(160,119),(90,172)]):
        f,r=data[a,b],data[b,a]
        im=crop(imgs[2*(a-1)+sign[a]],imgs[2*(b-1)+sign[b]],int(f['lag']))
        w,h=round(im.width*1.14),round(im.height*1.14)
        assert w<292 and h<565
        x=175+k*305
        text(x,184,f'{a}  +  {b}',32,navy,'mm')
        n=sum(int(t['joint_pick'])>0 for t in (f,r))
        col=teal if n else rust
        text(x,239,('Poza piątką','Jeden kierunek','Oba kierunki')[n],24,col,'mm')
        d.rounded_rectangle((x-144,275,x+144,825),12,'#EAF1F4')
        page.paste(im.resize((w,h),Image.Resampling.NEAREST),(x-w//2,550-h//2))
        for i,t in enumerate((f,r)):
            color=teal if int(t['joint_pick']) else grey
            text(x,865+46*i,f"Od {t['src']}     {t['base_rank']}  →  {t['joint_rank']}",25,color,'mm')
    text(33,973,'Zielony oznacza trafienie na końcowej liście pięciu numerów wspólnej dla wszystkich boków ścinka.',23,grey)
    text(33,1013,'Przykłady wybrane po ocenie. Granat oznacza obszar poza maską. Oba warianty stosują to samo przesunięcie.',22,grey)
    page.save(out/'RePaper_S09i_DARPA.png')
if __name__=='__main__':draw(*map(Path,sys.argv[1:]))
