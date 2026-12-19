"""Visualize accepted registration anchors; distinguish proposals from verified labels."""
import argparse,collections,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from key_s10bb2 import in_group
def run(files,calfile,keydir,refdir,out,figure):
    rows=[r for p in files for r in json.loads(p.read_text())['rows']];cal=json.loads(calfile.read_text())
    selected=[r for r in rows if in_group(r,cal)]
    groups={}
    for p in (6,7,8):
        rr=[r for r in selected if r['original'][0]['page']==p]
        a=[r['original'][0]['scale'] for r in rr];b=[r['reconstructed'][0]['scale'] for r in rr]
        groups[str(p-5)]=dict(n=len(rr),original_median=float(np.median(a)) if a else None,reconstructed_median=float(np.median(b)) if b else None,original_range=[min(a),max(a)] if a else None,reconstructed_range=[min(b),max(b)] if b else None)
    sample={s:dict(n=sum(r['sample']==s for r in rows),agreement=sum(r['sample']==s and bool(r['agreement']) for r in rows),registered=sum(r['sample']==s for r in selected)) for s in sorted({r['sample'] for r in rows})}
    key=json.loads((keydir/'key.json').read_text());summary=dict(sample=sample,**json.loads((keydir/'summary.json').read_text()))
    # groups from key summary are counts, retain calibration statistics separately.
    summary['scale_by_page']=groups
    out.write_text(json.dumps(summary,indent=2)+'\n')
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    canvas=Image.new('RGB',(1260,810),'white');d=ImageDraw.Draw(canvas)
    d.text((24,16),'RePaper S10bb2 | Rejestracja P5',font=f(30),fill='#13283a')
    d.text((24,60),f"{len(rows)} prób  •  {len(selected)} lokalizacji w granicach grup  •  {len(key)} roboczych par",font=f(20),fill='#46566a')
    ids={r[k] for r in key for k in ('src','dst')}
    for j,p in enumerate((6,7,8)):
        x=24+j*412;y=150;im=Image.open(refdir/f'page{p}-003.jpg').convert('RGB');scale=380/im.width;im=im.resize((380,round(im.height*scale)));canvas.paste(im,(x,y))
        rr=[r for r in selected if r['original'][0]['page']==p];d.text((x,112),f"Strona {p-5}  |  {len(rr)} lokalizacji",font=f(21),fill='#13283a')
        for r in rr:
            a=r['original'][0];cx=x+a['x']*scale;cy=y+a['y']*scale;col='#b91c1c' if r['id'] in ids else '#006d77'
            d.ellipse((cx-5,cy-5,cx+5,cy+5),fill=col,outline='white',width=1)
        g=groups[str(p-5)];d.text((x,640),f"Mediana skali: {g['original_median']:.4f}" if g['n'] else 'Brak oszacowania skali',font=f(19),fill='#13283a')
        d.text((x,670),f"Rekonstrukcja: {g['reconstructed_median']:.4f}" if g['n'] else '',font=f(17),fill='#46566a')
    d.ellipse((26,714,39,727),fill='#006d77');d.text((48,707),'Lokalizacja zgodna z oboma widokami',font=f(17),fill='#46566a')
    d.ellipse((26,746,39,759),fill='#b91c1c');d.text((48,739),'Fragment należący do roboczej pary (niepotwierdzonej)',font=f(17),fill='#46566a')
    d.text((24,778),'Nie jest to wynik modelu rekonstrukcji ani pełna rekonstrukcja dokumentu.',font=f(16),fill='#46566a')
    canvas.save(figure)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('calfile','keydir','refdir','out','figure'):p.add_argument(k,type=Path)
    p.add_argument('files',type=Path,nargs='+');a=p.parse_args();run(a.files,a.calfile,a.keydir,a.refdir,a.out,a.figure)
