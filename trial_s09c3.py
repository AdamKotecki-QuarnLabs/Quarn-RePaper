"""One real Polish agreement, same cut map on ten pages, one visible side."""
import sys, csv, json, hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import fitz
from shred_s09 import partition,pieces
from blind_s09c1 import FONT,sha
OUT=Path(__file__).parent/'docs/S09c3'
URL='https://www.gov.pl/attachment/bffc8c83-6e37-4259-b000-fe76ee63b879'
DIGEST='55fc1c295b299b469731fee5e26236ce95c199f2615ebd1cd53c61120b3599de'
def pages(path):
    assert sha(path)==DIGEST
    with fitz.open(path) as doc:
        for i in range(10):
            im=doc[i].get_pixmap(dpi=300,colorspace=fitz.csGRAY,alpha=False)
            yield np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width)
def maskmap(shape):
    return partition(shape,'cross38',300,20261217,False,0.35)
def savecsv(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def build(path,dest):
    dest.mkdir(exist_ok=True,parents=True)
    imgs=list(pages(path))
    mask=maskmap(imgs[0].shape)
    crops={k:(x,y,m) for k,x,y,m in pieces(mask) if m.sum()>=140}
    active=[]
    for i,img in enumerate(imgs):
        rng=np.random.default_rng(5110+i)
        active.extend((i,k) for k in crops if rng.random()>=.05)
    rng=np.random.default_rng(614)
    rng.shuffle(active)
    n=140;cw=70;ch=302
    entries=[];hashes={}
    font=ImageFont.truetype(FONT,16)
    print(mask.shape,mask.max(),len(crops),len(active),flush=True)
    for j,(i,k) in enumerate(active):
        if j%n==0:
            board=Image.new('RGB',(cw*20,ch*7),'#293d50')
            draw=ImageDraw.Draw(board)
        x,y,m=crops[k];h,w=m.shape
        v=imgs[i][y:y+h,x:x+w]
        flip=int(rng.integers(2))
        tile=Image.fromarray(np.dstack((np.where(m,v,0),m.astype('uint8')*255)),'LA').convert('RGBA')
        if flip:tile=tile.transpose(Image.Transpose.ROTATE_180)
        tile=tile.resize((max(1,round(w*.57)),max(1,round(h*.57))),Image.Resampling.LANCZOS)
        assert tile.width<=cw and tile.height<=ch-26
        px,py=j%20*cw,j%n//20*ch
        board.paste(tile,(px+(cw-tile.width)//2,py+24+(ch-24-tile.height)//2),tile)
        draw.rectangle((px+1,py,px+cw-2,py+22),fill='#102232')
        draw.text((px+cw//2,py+11),str(j+1),font=font,fill='white',anchor='mm')
        entries.append(dict(label=j+1,flip=flip,doc=f'P{i+1:02d}',piece=k,x=x,y=y,w=w,h=h,area=int(m.sum()),ink=int((m&(v<150)).sum())))
        if (j+1)%n==0 or j+1==len(active):
            name=f'{1+j//n:02d}.png'
            board.save(dest/name,compress_level=2)
            hashes[name]=sha(dest/name)
    savecsv(OUT/'key.csv',entries)
    (OUT/'plates.json').write_text(json.dumps(dict(sha256=DIGEST,source=URL,shape=mask.shape,pieces=len(crops),n=len(entries),hashes=hashes),indent=2)+'\n')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
