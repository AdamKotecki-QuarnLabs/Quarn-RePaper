"""Geometry controls on digital splits of actual physical masks, not P5 prediction."""
import argparse,csv,json,hashlib,collections
from pathlib import Path
import numpy as np
from PIL import Image
from key_s10ax import relation,mask_gap
from evaluate_s10ax import strict
SEED=51085
AMPLITUDES=(0,10,20,30,40)
SHIFTS=((0,0),(0,-45),(0,-30),(0,30),(0,45),(-20,0),(20,0))
def trim(mask,x=0,y=0):
    yy,xx=np.nonzero(mask)
    if not len(xx):return None
    x0,x1=xx.min(),xx.max()+1;y0,y1=yy.min(),yy.max()+1
    return mask[y0:y1,x0:x1],(int(x+x0),int(y+y0))
def split(mask,amplitude):
    h,w=mask.shape;yy=np.arange(h)[:,None];x=np.linspace(0,1,w)
    wave=1-np.abs(2*x-1)
    cut=np.rint(h/2+amplitude*(wave-.5)).astype(int)
    a=trim(mask & (yy<cut));b=trim(mask & (yy>=cut))
    if a is None or b is None:raise ValueError('empty half')
    return a,b
def image(m):
    rgba=np.zeros((*m.shape,4),np.uint8);rgba[...,3]=255*m.astype(np.uint8);return Image.fromarray(rgba)
def intersection(a,b,apos,bpos):
    ax,ay=apos;bx,by=bpos
    x0=max(ax,bx);y0=max(ay,by);x1=min(ax+a.shape[1],bx+b.shape[1]);y1=min(ay+a.shape[0],by+b.shape[0])
    if x0>=x1 or y0>=y1:return 0.
    z=a[y0-ay:y1-ay,x0-ax:x1-ax]&b[y0-by:y1-by,x0-bx:x1-bx]
    return float(z.sum()/min(a.sum(),b.sum()))
def measure(a,b,apos,bpos):
    ia,ib=image(a),image(b)
    ra=dict(x=apos[0]+ia.width/2,y=apos[1]+ia.height/2,scale=1)
    rb=dict(x=bpos[0]+ib.width/2,y=bpos[1]+ib.height/2,scale=1)
    geom=relation(ra,rb,ia.size,ib.size);mg=mask_gap(ia,ib,ra,rb)
    base=geom['dy']>0 and geom['overlap']>=.60
    box=base and abs(geom['gap'])<=20
    mask=base and strict({'mask_gap':[mg,mg]})
    col=intersection(a,b,apos,bpos)
    return dict(geometry=geom,mask_gap=mg,collision=col,box=bool(box),old=bool(box and mask),mask=bool(mask),mask_collision=bool(mask and col<=.02))
def run(folders,out):
    rng=np.random.default_rng(SEED);rows=[];selected=[]
    for f in folders:
        table=[r for r in csv.DictReader((f/'pieces.csv').open()) if not int(r.get('review',0))]
        count=0
        for i in rng.permutation(len(table)):
            r=table[i];p=f/'pieces'/f"{r['id']}.png";m=np.array(Image.open(p).convert('RGBA'))[...,3]>=128
            z=trim(m)
            if z is None:continue
            m,_=z;h,w=m.shape
            if w<35 or h<100 or m.mean()<.75:continue
            # Verify dataset digest where available.
            if r.get('sha256'):assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
            selected.append(dict(dataset=f.name,id=r['id'],shape=[h,w],area=int(m.sum())))
            for amp in AMPLITUDES:
                (a,ap),(b,bp)=split(m,amp)
                for dx,dy in SHIFTS:
                    pos=(bp[0]+dx,bp[1]+dy)
                    rows.append(dict(dataset=f.name,id=r['id'],amplitude=amp,dx=dx,dy=dy,exact=(dx==dy==0),**measure(a,b,ap,pos)))
            count+=1
            if count==12:break
        assert count==12,f'not enough eligible masks {f}'
    modes=('box','old','mask','mask_collision')
    def aggregate(rs):
        return {k:dict(n=len(rs),passed=sum(r[k] for r in rs)) for k in modes}
    summary=dict(selected=len(selected),splits=len([r for r in rows if r['exact']]),rows=len(rows),exact=aggregate([r for r in rows if r['exact']]),shifted=aggregate([r for r in rows if not r['exact']]),by_amplitude={str(a):aggregate([r for r in rows if r['exact'] and r['amplitude']==a]) for a in AMPLITUDES},by_shift={f'{a},{b}':aggregate([r for r in rows if r['dx']==a and r['dy']==b]) for a,b in SHIFTS})
    out.mkdir(exist_ok=True,parents=True);(out/'synthetic_controls.json').write_text(json.dumps(dict(selected=selected,rows=rows),indent=2)+'\n');(out/'synthetic_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('folders',type=Path,nargs='+');a=p.parse_args();run(a.folders,a.out)
