"""Audit visual: blind review + controlled geometry outcomes."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def run(folder,panels,output):
    j=json.loads((folder/'review_join.json').read_text());s=json.loads((folder/'synthetic_summary.json').read_text())
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    im=Image.new('RGB',(1260,920),'white');d=ImageDraw.Draw(im)
    d.text((24,16),'RePaper S10bb4 | Niezależny audyt geometrii',font=f(30),fill='#13283a')
    d.text((24,65),'Ślepa ocena P5: 2 potwierdzone, 3 niejednoznaczne, 0 odrzuconych',font=f(21),fill='#0e7490')
    d.text((24,96),'Drugi agent: 15/19 potwierdzonych na archiwalnych P2–P4; 4 niejednoznaczne.',font=f(18),fill='#46566a')
    d.text((24,134),'Kontrola cyfrowych podziałów 36 fizycznych masek',font=f(23),fill='#13283a')
    modes=[('Prostokąt + maska','old'),('Tylko maska','mask'),('Maska + kolizja ≤2%','mask_collision')]
    colors=['#64748b','#0e7490','#2c8555']
    for jmode,(label,k) in enumerate(modes):
        y=205+jmode*60;d.text((24,y+3),label,font=f(18),fill='#13283a')
        for x,data,n,label2 in [(305,s['exact'],180,'poprawne'),(770,s['shifted'],1080,'przesunięte')]:
            v=data[k]['passed'];d.rectangle((x,y,x+330,y+28),fill='#edf1f4');d.rectangle((x,y,x+330*v/n,y+28),fill=colors[jmode]);d.text((x+340,y+3),f'{v}/{n}',font=f(18),fill='#13283a')
    d.text((305,172),'Poprawne położenia – więcej lepiej',font=f(16),fill='#46566a');d.text((770,172),'Błędne przesunięcia – mniej lepiej',font=f(16),fill='#46566a')
    d.text((24,385),'Dwa przypadki potwierdzone przez świeżego agenta (P5)',font=f(22),fill='#13283a')
    for i,r in enumerate(q for q in j['p5'] if q['review']=='confirmed'):
        x=24+i*620;y=427
        crop=Image.open(panels/f"{r['review_id']}.png").convert('RGB');crop.thumbnail((595,385));im.paste(crop,(x,y+30))
        d.text((x,y),f"{r['review_id']} | potwierdzony wizualnie",font=f(18),fill='#0e7490')
        c=r['case'];d.text((x,850),f"Próg maski: {'TAK' if c['mask_only_pass'] else 'NIE'} | Limit kolizji 2%: NIE",font=f(17),fill='#b91c1c')
    d.text((24,889),'Żadna z tych par nie weszła do zamrożonego klucza transferu P5.',font=f(17),fill='#46566a')
    im.save(output)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','panels','output'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.folder,a.panels,a.output)
