"""Blind photo plates. Physical pieces (A) and simulated crosscuts of genuine scans (B/C)."""
import sys,csv,zipfile,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from ends_s08l2 import parts
from blind_s09c1 import FONT,sha,verify,index
from match_s08i import reference
from shred_s09 import partition,pieces
OUT=Path(__file__).parent/'docs/S09c2'

def show(root,t,items,seed):
    dest=root/('puzzle_'+t)
    dest.mkdir(exist_ok=True)
    physical=t=='a'
    nx,ny,cw,ch,scale=(16,3,111,530,1.) if physical else (20,5,75,363,.70)
    rng=np.random.default_rng(seed)
    n=nx*ny
    font=ImageFont.truetype(FONT,17 if physical else 15)
    records=[];hashes={}
    for j,k in enumerate(rng.permutation(len(items))):
        if j%n==0:
            board=Image.new('RGB',(cw*nx,ch*ny),'#293d50')
            draw=ImageDraw.Draw(board)
        tile,info=items[k]
        flip=int(rng.integers(2))
        if flip:tile=tile.transpose(Image.Transpose.ROTATE_180)
        if scale!=1:
            tile=tile.resize(tuple(max(1,round(z*scale)) for z in tile.size),Image.Resampling.LANCZOS)
        assert tile.width<=cw and tile.height<=ch-28
        x,y=(j%nx)*cw,(j%n//nx)*ch
        board.paste(tile,(x+(cw-tile.width)//2,y+26+(ch-28-tile.height)//2),tile)
        draw.rectangle((x+1,y,x+cw-2,y+23),fill='#102232')
        draw.text((x+cw//2,y+11),str(j+1),font=font,fill='white',anchor='mm')
        records.append(dict(label=j+1,flip=flip,**info))
        if (j+1)%n==0 or j+1==len(items):
            name=f'{1+j//n:02d}.png'
            board.save(dest/name)
            hashes[name]=sha(dest/name)
    with (OUT/f'{t}_key.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n');w.writeheader();w.writerows(records)
    (OUT/f'{t}_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print(t,len(items),len(hashes),flush=True)

def cut():
    return partition((3300,2520),'cross38',300,20261217,False,0.35)

def build(root,darpa,archive):
    a=[(Image.fromarray(img[:,:,[2,1,0,3]]),dict(region=name)) for name,img in parts(darpa)]
    assert len(a)==189
    show(root,'a',a,611)
    verify(archive)
    labels=cut()
    counts=[]
    b=[];c=[]
    with zipfile.ZipFile(archive) as z:
        for i,(doc,_,path) in enumerate(list(index(z,'D2'))[:3]):
            raw=reference(z,path)
            assert raw.shape==labels.shape
            rng=np.random.default_rng(5110+i)
            dropped=tiny=0
            for k,x,y,mask in pieces(labels):
                area=int(mask.sum())
                if area<140:
                    tiny+=1
                    continue
                if rng.random()<.05:
                    dropped+=1
                    continue
                h,w=mask.shape
                v=raw[y:y+h,x:x+w]
                im=Image.fromarray(np.dstack((np.where(mask,v,0),mask.astype('uint8')*255)),'LA').convert('RGBA')
                obj=(im,dict(doc=doc,piece=k,x=x,y=y,w=w,h=h,area=area,ink=int((mask&(v<150)).sum())))
                c.append(obj)
                if i==1:b.append(obj)
            counts.append(dict(doc=doc,total=int(labels.max()),tiny=tiny,missing=dropped))
    show(root,'b',b,612)
    show(root,'c',c,613)
    (OUT/'counts.json').write_text(json.dumps(counts,indent=2)+'\n')
if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
