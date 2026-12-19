"""Visual summary of ranking on held-apart archived P4 cases."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def run(root,folder,review,out):
    s=json.loads((folder/'summary.json').read_text());rows=json.loads((folder/'rows.json').read_text());rtest=[r for r in rows if r['phase']=='test']
    controls={r['review_id']:r['case'] for r in json.loads(review.read_text())['controls']}
    chosen=s['chosen'];font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    im=Image.new('RGB',(1260,790),'white');d=ImageDraw.Draw(im)
    d.text((25,16),'RePaper S10bb5 | Geometria z niepewnością',font=f(30),fill='#13283a')
    d.text((25,62),'Archiwalna próba P4 odłożona na potrzeby sprintu; 6 par, 24 inne ID na parę.',font=f(18),fill='#46566a')
    d.text((25,103),'Pozycja prawdziwego sąsiada (niżej = lepiej)',font=f(22),fill='#13283a')
    for j,r in enumerate(rtest):
        y=150+j*44;d.text((25,y),r['review'],font=f(18),fill='#13283a')
        for k,mode,col in [(0,'nominal','#64748b'),(1,chosen,'#0e7490')]:
            rank=s['test'][mode]['ranks'][j];x=155+(rank-1)*35
            d.line((155,y+10+k*15,x,y+10+k*15),fill=col,width=6);d.ellipse((x-5,y+5+k*15,x+5,y+15+k*15),fill=col);d.text((x+10,y-2+k*15),str(int(rank)),font=f(14),fill=col)
    d.text((155,421),'1',font=f(15),fill='#46566a');d.text((995,421),'25',font=f(15),fill='#46566a')
    d.rectangle((25,451,40,465),fill='#64748b');d.text((49,446),'Pozycja nominalna',font=f(16),fill='#46566a')
    d.rectangle((250,451,265,465),fill='#0e7490');d.text((275,446),'Korekta ±6 px',font=f(16),fill='#46566a')
    d.text((25,493),'Podsumowanie P4',font=f(22),fill='#13283a')
    for j,(label,old,new) in enumerate([('Średnia pozycja','13,17','11,17'),('Top 3','0/6','0/6'),('MRR (wyżej = lepiej)','0,1098','0,1045')]):
        y=540+j*48;d.text((25,y),label,font=f(18),fill='#13283a');d.text((460,y),old,font=f(19),fill='#64748b');d.text((750,y),new,font=f(19),fill='#0e7490')
    d.text((25,695),'Wniosek: korekta pozycji pomaga częściowo, lecz nie poprawia rankingu czołowych hipotez.',font=f(18),fill='#13283a')
    d.text((25,730),'Inne ID z tej samej układanki są kontrolą podmiany przy danym położeniu, nie pełnym kluczem negatywnym.',font=f(15),fill='#46566a')
    d.text((25,755),'Brak promocji i brak predykcji P5.',font=f(16),fill='#46566a')
    im.save(out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','folder','review','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.root,a.folder,a.review,a.out)
