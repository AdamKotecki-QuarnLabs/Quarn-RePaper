"""Re-render the frozen key against both recovered reference views.
No prediction scores are loaded; visual inspection is distinct from algorithm evaluation,
but the same reviewer is not independent. Does not change the key.
"""
import json,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from key_s10ax import refs,box
from evaluate_s10ax import sha

def run(root,folders,regs,images):
    key=json.loads((root/'key.json').read_text()); assert sha(root/'key.json')==(root/'key.sha256').read_text().split()[0]
    out=root/'reference_audit';out.mkdir(exist_ok=True)
    for ds,folder,reg,(f1,f2) in zip(('p2','p3','p4'),folders,regs,images):
        r=json.loads(reg.read_text());rows=r if isinstance(r,list) else r['rows'];rr={x['id']:x for x in rows}
        pics=[Image.open(f).convert('RGB') for f in (f1,f2)]
        if ds=='p2':pics=[im.crop(b) for im,b in zip(pics,[(15,86,438,633),(24,36,564,724)])]
        for k,r in enumerate(key[ds],1):
            a,b=[rr[r[x]] for x in ('src','dst')]
            av,bv=refs(a,ds),refs(b,ds)
            ia,ib=[Image.open(folder/'pieces'/f"{r[x]}.png").convert('RGBA') for x in ('src','dst')]
            if r['src_turn']:ia=ia.rotate(180)
            if r['dst_turn']:ib=ib.rotate(180)
            c=Image.new('RGB',(800,530),'white');draw=ImageDraw.Draw(c)
            draw.text((8,5),f"{ds.upper()} #{k} {r['src']} / {r['dst']}  strict={r['strict']}",fill='black')
            for j,(u,v,pic) in enumerate(zip(av,bv,pics)):
                A,B=box(u,ia.size),box(v,ib.size);x0,y0=np.minimum(A[:2],B[:2])-2;x1,y1=np.maximum(A[2:],B[2:])+2
                x0,y0=int(np.floor(x0)),int(np.floor(y0));x1,y1=int(np.ceil(x1)),int(np.ceil(y1))
                zoom=min(184/(x1-x0),480/(y1-y0))
                size=(max(1,round((x1-x0)*zoom)),max(1,round((y1-y0)*zoom)))
                im=Image.new('RGBA',size,'#ededed')
                for fragment,bb in ((ia,A),(ib,B)):
                    im.alpha_composite(fragment.resize((max(1,round((bb[2]-bb[0])*zoom)),max(1,round((bb[3]-bb[1])*zoom)))),(round((bb[0]-x0)*zoom),round((bb[1]-y0)*zoom)))
                c.paste(im.convert('RGB'),(j*400,36));c.paste(pic.crop((x0,y0,x1,y1)).resize(size),(j*400+200,36))
                draw.text((j*400,22),'fragmenty',fill='black');draw.text((j*400+200,22),'referencja',fill='black')
            c.save(out/f'{ds}_{k:02}.png')
    (out/'sources.json').write_text(json.dumps({str(f):sha(f) for pair in images for f in pair},indent=2)+'\n')
if __name__=='__main__':
    root=Path(sys.argv[1])
    run(root,[Path('p2'),Path('p3'),Path('p4')],[Path('refs2/registration.json'),Path('refs3/registration.json'),Path('refs4/key/registration.json')],[(root/'official.png',root/'duke.jpg'),(Path('refs3/p3-003.jpg'),Path('refs3/p3-004.jpg')),(Path('refs4/key/original_aligned.png'),root/'ref/p4/p4-004.jpg')])
