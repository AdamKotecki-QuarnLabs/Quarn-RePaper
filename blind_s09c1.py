"""One visual, prompt-only trial. Prepare sheets using only the shuffled physical strips."""
import sys,hashlib,zipfile,json,io
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from freeze_s08i import index,readstrip,verify
OUT=Path(__file__).parent/'docs/S09c1'
FONT='/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf'
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sheets(archive,dest):
    verify(archive)
    with zipfile.ZipFile(archive) as z:
        doc,keys,_=list(index(z,'D2'))[1]
        assert doc=='D002' and len(keys)==28
        perm=np.random.default_rng(202612171531).permutation(len(keys))
        data=[readstrip(z,keys[k]) for k in perm]
    out={}
    font=ImageFont.truetype(FONT,24)
    for first in (0,14):
        parts=[]
        for m,g in data[first:first+14]:
            assert g.shape[0]==3483
            parts.append((Image.fromarray(np.where(m,g,168).astype('uint8')),m))
        for j in range(3):
            y=j*1161
            bands=[]
            for im,mask in parts:
                band=im.crop((0,y,im.width,y+1161))
                valid=np.where(mask[y:y+1161])[1]
                bands.append(band.crop((int(valid.min()),0,int(valid.max())+1,1161)))
            w=sum(im.width+14 for im in bands)
            plate=Image.new('L',(w,1241),168)
            draw=ImageDraw.Draw(plate)
            x=7
            for i,im in enumerate(bands,first+1):
                plate.paste(im,(x,40))
                for top in (0,1201):
                    draw.rectangle((x,top,x+im.width-1,top+39),fill=45)
                    draw.text((x+im.width/2,top+19),f'{i:02d}',fill=255,font=font,anchor='mm')
                x+=im.width+14
            name=f'{1+first//14+2*j}.png'
            plate.save(dest/name)
            out[name]=sha(dest/name)
    manifest=dict(position_of_label=(perm+1).tolist(),sheets=out)
    return manifest
if __name__=='__main__':
    dest=Path(sys.argv[2])
    dest.mkdir(exist_ok=True)
    obj=sheets(Path(sys.argv[1]),dest)
    (dest.parent/'key_s09c1.json').write_text(json.dumps(obj,indent=2)+'\n')
