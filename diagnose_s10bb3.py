"""Exploratory near-seams excluded by bounding boxes; NOT a transfer key."""
import argparse,json,itertools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from key_s10bb2 import in_group,panel,VIEWS
from key_s10ax import relation,mask_gap
from evaluate_s10ax import strict
def run(files,folder,refdir,aligned,calfile,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[r for p in files for r in json.loads(p.read_text())['rows']]
    cal=json.loads(calfile.read_text());ok=[r for r in rows if in_group(r,cal)]
    ims={r['id']:Image.open(folder/'pieces'/f"{r['id']}.png").convert('RGBA') for r in ok}
    cases=[]
    for a,b in itertools.permutations(ok,2):
        if a['agreement']['group']!=b['agreement']['group']:continue
        ia,ib=ims[a['id']],ims[b['id']]
        vals=[relation(a[v][0],b[v][0],ia.size,ib.size) for v in VIEWS]
        if not (min(v['dy'] for v in vals)>0 and min(v['overlap'] for v in vals)>=.60 and 20<max(abs(v['gap']) for v in vals)<=35 and abs(vals[0]['dx']-vals[1]['dx'])<=12):continue
        ta,tb=a['original'][0]['turn'],b['original'][0]['turn']
        aa=ia.rotate(180) if ta else ia;bb=ib.rotate(180) if tb else ib
        m=[mask_gap(aa,bb,a[v][0],b[v][0]) for v in VIEWS]
        r=dict(src=a['id'],dst=b['id'],src_turn=ta,dst_turn=tb,group=a['agreement']['group'],references=vals,mask_gap=m,review='uncertain',diagnostic_only=True)
        r['mask_only_pass']=strict(r);cases.append(r)
        panel(r,a,b,ia,ib,refdir,aligned,out/f'D{len(cases):02}.png')
    (out/'diagnostic.json').write_text(json.dumps(cases,indent=2)+'\n')
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    canvas=Image.new('RGB',(1260,140+290*((len(cases)+1)//2)), 'white');d=ImageDraw.Draw(canvas)
    d.text((24,16),'RePaper S10bb3 | Styki poza progiem prostokąta',font=f(28),fill='#13283a')
    d.text((24,54),f"{len(cases)} diagnostycznych przypadków, {sum(r['mask_only_pass'] for r in cases)} spełnia progi maski; żaden nie należy do klucza P5.",font=f(18),fill='#46566a')
    d.text((24,83),'Prostokąty mogą na siebie zachodzić, mimo że nieregularne obrysy pasują. Wymaga niezależnego audytu.',font=f(16),fill='#46566a')
    for j,r in enumerate(cases):
        x=24+(j%2)*620;y=125+(j//2)*290
        d.text((x,y),f"D{j+1:02} | {r['group']} | maska: {'TAK' if r['mask_only_pass'] else 'NIE'}",font=f(17),fill='#0e7490' if r['mask_only_pass'] else '#b91c1c')
        im=Image.open(out/f'D{j+1:02}.png');im=im.crop((0,0,800,510));im.thumbnail((600,215));canvas.paste(im,(x,y+25))
        d.text((x,y+244),f"Przerwa prostokątów: {r['references'][0]['gap']:.1f} / {r['references'][1]['gap']:.1f} px skanu",font=f(15),fill='#46566a')
    canvas.save(out/'diagnostic.png');print(len(cases),sum(r['mask_only_pass'] for r in cases))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','refdir','aligned','calfile','out'):p.add_argument(k,type=Path)
    p.add_argument('files',type=Path,nargs='+');a=p.parse_args();run(a.files,a.folder,a.refdir,a.aligned,a.calfile,a.out)
