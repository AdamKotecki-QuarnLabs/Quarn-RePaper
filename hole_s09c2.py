"""Audit the three incorrect B edges against all locations including dropped pieces."""
from score_s09c2 import OUT,read,simulated,cut
import sys,zipfile,json
from pathlib import Path
from PIL import Image,ImageDraw
from match_s08i import reference
from freeze_s08i import index,verify
import numpy as np

def audit():
    b=read('b_key.csv')
    bad={(r['axis'],int(r['first']),int(r['second'])) for r in read('b_pairs.csv') if r['oriented']=='0'}
    overlap=set.intersection(*[{a,b} for _,a,b in bad])
    assert overlap=={43}
    extras=sorted(set(range(1,433))-{int(r['piece']) for r in b})
    complete=b+[dict(label=str(406+j),doc='D002',piece=str(k),flip='0') for j,k in enumerate(extras)]
    _,truth=simulated(complete)
    candidates=[int(r['piece']) for r in complete if all(
        (d,int(r['label']) if i==43 else i,int(r['label']) if j==43 else j) in truth for d,i,j in bad)]
    assert candidates==[58] and 58 in extras
    return dict(label=43,actual_piece=int(b[42]['piece']),compatible_with_all_three=candidates,
                compatible_present=False,other_labels=[213,353,358])

def make(archive,work):
    info=audit()
    verify(archive)
    with zipfile.ZipFile(archive) as z:
        page=reference(z,list(index(z,'D2'))[1][2])
    labels=cut()
    rgb=np.repeat(page[:,:,None],3,axis=2).astype('f')
    for key,value in [(58,[255,175,38]),(106,[222,80,74])]:
        mask=labels==key
        rgb[mask]=rgb[mask]*.48+np.array(value)*.52
    Image.fromarray(rgb.astype('uint8')).crop((156,210,935,1035)).save(work/'hole.png')
    (OUT/'hole.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':make(*map(Path,sys.argv[1:]))
