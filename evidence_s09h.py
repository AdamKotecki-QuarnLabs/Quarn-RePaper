"""Diagnostic contact sheet from real scans. No painted strokes or gap completion."""
from audit_s09h import OUT, np, read, images, physical, Path, sys
from PIL import Image,ImageDraw,ImageFont
from blind_s09c1 import FONT

def crop(a,b,t):
    lo=max(0,t);hi=min(len(a),len(b)+t)
    a=a[lo:hi];b=b[lo-t:hi-t]
    m=a[:,:,3]>0;n=b[:,:,3]>0
    x=int((m.shape[1]-m[:,::-1].argmax(1)-n.argmax(1)).max())+1
    im=Image.new('RGB',(x+97,len(a)),'#142E44')
    for arr,dx in [(a,0),(b,x)]:
        patch=Image.fromarray(arr[:,:,[2,1,0,3]])
        im.paste(patch,(dx,0),patch)
    return im

def montage(folder,out):
    imgs=images(folder)
    sign,_,_=physical(read(OUT.parent/'S09c2/a_key.csv'))
    data={(int(r['a']),int(r['b'])):r for r in read(OUT/'directions.csv')[::2]}
    navy='#142E44';teal='#00695D';grey='#455E70'
    page=Image.new('RGB',(1536,1000),'white')
    d=ImageDraw.Draw(page)
    def text(x,y,s,n,color=navy,anchor='lm'):
        d.text((x,y),s,font=ImageFont.truetype(FONT,n),anchor=anchor,fill=color)
    text(32,55,'RePaper   /   DARPA     •     Długie krawędzie po cięciu krzyżowym',39)
    text(32,118,'Każdy panel pokazuje wspólny odcinek dwóch ścinków w tym samym powiększeniu.',27,grey)
    for k,(a,b,alt,title,line,label) in enumerate([
        (73,157,False,'W piątce','Pozycje 1 i 1','na obu listach'),
        (90,172,False,'Poza piątką','Pozycje 69 i 70','dla właściwego boku'),
        (75,121,False,'Bez śladu przy styku','Pozycje 3 i 4','na listach końcowych'),
        (16,108,False,'Błędny pion','Pierwsza propozycja','poza tolerancją'),
        (16,108,True,'Drugi wariant','Druga propozycja','w tolerancji')]):
        r=data[a,b];dy=int(r['alt2' if alt else 'guess'])
        im=crop(imgs[2*(a-1)+sign[a]],imgs[2*(b-1)+sign[b]],dy)
        w,h=round(im.width*1.18),round(im.height*1.18)
        assert w<292 and h<565
        x=168+k*300
        text(x,191,f'{a}  +  {b}',30,teal,'mm')
        text(x,237,title,24,navy,'mm')
        d.rounded_rectangle((x-144,270,x+144,840),10,'#EAF1F4')
        page.paste(im.resize((w,h),Image.Resampling.NEAREST),(x-w//2,555-h//2))
        text(x,882,line,23,navy,'mm')
        text(x,916,label,22,grey,'mm')
    text(33,970,'Przykłady wybrane po ocenie. Granat oznacza przestrzeń poza maską papieru. Braki pozostają widoczne.',22,grey)
    page.save(out/'RePaper_S09h_DARPA.png')
if __name__=='__main__':montage(*map(Path,sys.argv[1:]))
