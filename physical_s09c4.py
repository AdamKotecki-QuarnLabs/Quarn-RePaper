"""One unchanged transfer check. S08l.2 provides approximate reference pairs only."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
from ends_s08l2 import parts
from score_s09c4 import OUT,table,sha

def extract(folder,dest):
    dest.mkdir(exist_ok=True,parents=True)
    data=list(parts(folder))
    assert len(data)==189
    rng=np.random.default_rng(611)
    for n,k in enumerate(rng.permutation(len(data)),1):
        region,img=data[k]
        im=Image.fromarray(img[:,:,[2,1,0,3]]).convert('LA')
        im=im.crop(im.getbbox())
        if rng.integers(2):im=im.transpose(Image.Transpose.ROTATE_180)
        im.save(dest/f'{n:04d}.png')
def assess(folder):
    from score_s09c2 import physical
    signs,targets,_=physical(table(OUT/'../S09c2/a_key.csv'))
    data={}
    for method in ('base','mutual'):
        path=folder/(method+'.csv')
        pred=table(path)
        res={'sha256':sha(path),'tiles_with_candidates':len(set(r['id'] for r in pred))}
        for kind in ['XY','X','Y']:
            ref=set()
            for d,a,b in targets:
                if d not in kind:continue
                for i,j,back in ((a,b,0),(b,a,1)):
                    side=('RL' if d=='X' else 'BT')[signs[i]^back]
                    ref.add((i,j,side,signs[i]^signs[j]))
            z={'directed':len(ref)}
            for q in ['rank','side_rank']:
                choices={(int(r['id']),int(r['candidate']),r['side'],int(r['turn'])) for r in pred if 0<int(r[q])<=5}
                z[q]=len(ref&choices)
            res[kind]=z
        data[method]=res
    print(data)
    (OUT/'physical.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':globals()[sys.argv[1]](*map(Path,sys.argv[2:]))
