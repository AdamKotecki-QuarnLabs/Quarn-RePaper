"""Summarize reference pilot, not model accuracy or physical seam verification."""
import argparse,collections,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def run(pilot,folder,refdir,out,figure):
    d=json.loads((pilot/'pilot.json').read_text());rr=d['rows']
    both=[r for r in rr if r['agreement']]
    same=[r for r in rr if r['original'] and r['reconstructed'] and r['original'][0]['page']==r['reconstructed'][0]['page'] and r['original'][0]['turn']==r['reconstructed'][0]['turn']]
    close=[r for r in same if np.hypot(r['original'][0]['x']-r['reconstructed'][0]['x'],r['original'][0]['y']-r['reconstructed'][0]['y'])<=12]
    hist={k:dict(sorted(collections.Counter(str(r[k][0]['scale']) for r in rr if r[k]).items())) for k in ('original','reconstructed')}
    summary=dict(n=len(rr),same_page_turn=len(same),same_location=len(close),agreement=len(both),groups=dict(collections.Counter(r['agreement']['group'] for r in both)),scale_hist=hist,agreement_rows=both)
    out.write_text(json.dumps(summary,indent=2)+'\n')
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    canvas=Image.new('RGB',(1080,450+210*len(both)), '#ffffff');dr=ImageDraw.Draw(canvas)
    dr.text((25,18),'RePaper S10bb | Kalibracja P5 (pilotaż)',font=f(30),fill='#13283a')
    dr.text((25,61),'Lokalizacja na podstawie referencji, nie wyniki generatora par.',font=f(18),fill='#46566a')
    stages=[('Ścinki z pismem',len(rr)),('Ta sama strona i orientacja',len(same)),('Pozycja zgodna do 12 px',len(close)),('Wszystkie progi zgodności',len(both))]
    for j,(label,n) in enumerate(stages):
        y=105+j*46;dr.text((25,y),label,font=f(19),fill='#13283a');dr.rectangle((340,y,970,y+25),fill='#e9eef2');dr.rectangle((340,y,340+630*n/max(1,len(rr)),y+25),fill='#0e7490');dr.text((984,y),str(n),font=f(19),fill='#13283a')
    dr.text((25,307),'Skala najlepszych dopasowań (nie zatwierdzona kalibracja)',font=f(19),fill='#13283a')
    for x,col,label in [(675,'#0e7490','oryginał'),(825,'#e59235','rekonstrukcja')]:
        dr.rectangle((x,307,x+13,320),fill=col);dr.text((x+19,302),label,font=f(14),fill='#13283a')
    scales=sorted(set(hist['original'])|set(hist['reconstructed']),key=float);peak=max(1,*[v for h in hist.values() for v in h.values()])
    for j,s in enumerate(scales):
        x=45+j*100
        for k,col,dx in [('original','#0e7490',0),('reconstructed','#e59235',29)]:
            v=hist[k].get(s,0);h=75*v/peak;dr.rectangle((x+dx,408-h,x+dx+24,408),fill=col)
        dr.text((x,414),s,font=f(14),fill='#13283a')
    for j,r in enumerate(both):
        y=450+j*210;dr.text((25,y+3),f"Próba {j+1} | {r['agreement']['group']} | błąd {r['agreement']['projection_error']:.1f} px",font=f(18),fill='#13283a')
        im=Image.open(folder/'pieces'/f"{r['id']}.png").convert('RGBA');im=im.rotate(180) if r['original'][0]['turn'] else im
        for k,v in enumerate(('original','reconstructed')):
            a=r[v][0];ref=Image.open(refdir/f"page{a['page']}-003.jpg" if k==0 else pilot/f"aligned_{a['page']}.jpg").convert('RGB');w,h=im.width*a['scale'],im.height*a['scale'];b=(round(a['x']-w/2),round(a['y']-h/2),round(a['x']+w/2),round(a['y']+h/2));crop=ref.crop(b)
            sz=(max(1,round(w*min(3,150/h))),max(1,round(h*min(3,150/h))))
            x=25+k*520;thumb=im.resize(sz);canvas.paste(thumb,(x,y+30),thumb);canvas.paste(crop.resize(sz),(x+180,y+30));dr.text((x,y+185),'ścinek',font=f(13),fill='#46566a');dr.text((x+180,y+185),('oryginał' if k==0 else 'rekonstrukcja'),font=f(13),fill='#46566a')
    canvas.save(figure)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('pilot','folder','refdir','out','figure'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.pilot,a.folder,a.refdir,a.out,a.figure)
