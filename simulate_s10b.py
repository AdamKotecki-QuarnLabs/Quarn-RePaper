"""Generate controlled digital tray scans from the private S10a operator kit.

This is NOT physical acquisition. Solver must never receive the source or
custodian work directory. Nominal rectangular cuts; fixed 0/180 rotations.
"""
import argparse, csv, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from physical_s10a import slot_box, prepare, load_key

def run(pdf,key,custody,blind,dpi=300,seed=20261218):
    custody=Path(custody); custody.mkdir(parents=True,exist_ok=False)
    raster=custody/'raster'; raster.mkdir()
    scans=custody/'scans'; scans.mkdir()
    subprocess.run(['pdftoppm','-r',str(dpi),'-png',str(pdf),str(raster/'page')],check=True)
    rows=load_key(key); rng=np.random.default_rng(seed)
    pages={s:Image.open(raster/f'page-{i}.png').convert('L') for i,s in enumerate('ABCD',1)}
    scale=dpi/25.4
    trays={t:Image.new('RGB',(round(210*scale),round(297*scale)),(9,9,9)) for t in {r['tray'] for r in rows if r['present']=='1'}}
    for r in rows:
        if r['present']!='1':continue
        col=int(r['col'])-1; row=int(r['row'])-1
        x0=round((15+30*col)*scale);x1=round((15+30*(col+1))*scale)
        y0=round((28.5+40*row)*scale);y1=round((28.5+40*(row+1))*scale)
        piece=pages[r['sheet']].crop((x0,y0,x1,y1)).filter(ImageFilter.GaussianBlur(float(rng.uniform(.25,.65))))
        a=np.array(piece,dtype=np.float32)
        a=np.clip(a*rng.uniform(.94,1.0)+rng.normal(0,1.5,a.shape)+rng.uniform(0,3),0,255).astype('uint8')
        piece=Image.fromarray(a).convert('RGB')
        if r['rotation']=='180':piece=piece.rotate(180)
        x0,y0,x1,y1=slot_box(int(r['slot']),dpi)
        x=(x0+x1-piece.width)//2+int(rng.integers(-8,9));y=(y0+y1-piece.height)//2+int(rng.integers(-8,9))
        trays[r['tray']].paste(piece,(x,y))
    for t,im in trays.items(): im.save(scans/f'{t}.png')
    return prepare(key,scans,blind,dpi,'ABC')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pdf');p.add_argument('key');p.add_argument('custody');p.add_argument('blind');p.add_argument('--dpi',type=int,default=300);p.add_argument('--seed',type=int,default=20261218)
    a=p.parse_args();print(run(a.pdf,a.key,a.custody,a.blind,a.dpi,a.seed))
