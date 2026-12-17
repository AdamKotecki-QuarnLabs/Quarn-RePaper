"""Stress check. Relabel and independently turn the plate images before rerunning."""
import sys,csv,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from score_s09c4 import table,savecsv,OUT,sha
def apply(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(535720)
    paths=sorted(src.glob('*.png'))
    for i,k in enumerate(rng.permutation(len(paths)),1):
        turn=rng.integers(2)
        with Image.open(paths[k]) as im:
            if turn:im=im.transpose(Image.Transpose.ROTATE_180)
            im.save(dest/f'{i:04d}.png',compress_level=1)
def check(path,detail):
    import json
    rng=np.random.default_rng(535720)
    perm=rng.permutation(4312)+1
    flips=rng.integers(2,size=4312)
    truth={(int(p['id']),int(p['target']),p['side'],int(p['turn'])) for p in table(detail)}
    pred=table(path);found=set();safe=set();hits=strong=0
    for p in pred:
        if not 0<int(p['rank'])<=5:continue
        i,j=int(p['id'])-1,int(p['candidate'])-1
        side=p['side'].translate(str.maketrans('RLBT','LRTB')) if flips[i] else p['side']
        if (perm[i],perm[j],side,int(p['turn'])^flips[i]^flips[j]) in truth:
            found.add(i);hits+=1
            if int(p['last'])<=5:safe.add(i);strong+=1
    res=dict(sha256=sha(path),turned=int(sum(flips)),hit5=hits,safe5=strong,pieces=len(found),pieces_safe=len(safe))
    print(res)
    (OUT/'scramble.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':globals()[sys.argv[1]](*map(Path,sys.argv[2:]))
