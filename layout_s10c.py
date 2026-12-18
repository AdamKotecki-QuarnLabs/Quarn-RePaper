"""Generate full candidate layouts from frozen pair rankings, independent of key."""
import argparse,csv,json,math,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from collections import defaultdict

def run(inventory,predictions,ocr,out,exe,steps=40000,rounds=5,seed=6103):
    inv=list(csv.DictReader(open(inventory)));pred=list(csv.DictReader(open(predictions)))
    ori={r['id']:int(r['ori']) for r in csv.DictReader(open(ocr))}
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    groups=defaultdict(list)
    for r in inv:groups[r['group']].append(r)
    result=[]
    for gi,(g,rs) in enumerate(sorted(groups.items())):
        ids=[r['id'] for r in rs];idx={k:i for i,k in enumerate(ids)};n=len(ids);pages=2 if g=='C' else 1
        assert n in (32,36,64)
        mats={d:np.full((n+1,n+1),13,dtype=int) for d in ['RIGHT','DOWN','LEFT','UP']}
        acc=set()
        for r in pred:
            if r['group']!=g:continue
            i,j=idx[r['from_id']],idx[r['to_id']];d=r['direction'];mats[d][i,j]=int(r['rank'])
            if r['accepted']=='1':acc.add((i,d,j))
        def mat(d,op):
            a=mats[d];b=mats[op].T
            v=3*(np.where(a<=12,1/np.sqrt(a),0)+np.where(b<=12,1/np.sqrt(b),0))
            # Prioritize local high-confidence anchors but do not hard-lock them.
            for i,j in [(i,j) for i,dd,j in acc if dd==d]:v[i,j]+=4
            v[n,:]=v[:,n]=0;return v
        path=out/f'{g}.in'
        with path.open('w') as f:
            f.write(f'{n} {pages} {steps} {rounds} {seed+gi}\n')
            for m in (mat('RIGHT','LEFT'),mat('DOWN','UP')):np.savetxt(f,m,fmt='%.8f')
        subprocess.run([str(Path(exe).resolve()),str(path),str(out/f'{g}.states'),str(out/f'{g}.log.csv')],check=True)
        for l in (out/f'{g}.states').read_text().splitlines():
            arm,rank,objective,*flat=l.split();boards=np.array(flat,dtype=int).reshape(pages,6,6)
            assert sorted(x for x in boards.ravel() if x!=n)==list(range(n))
            assert all((p!=n).sum()==n//pages for p in boards)
            board=[[[None if x==n else ids[x] for x in row] for row in p]for p in boards]
            result.append(dict(group=g,arm=int(arm),rank=int(rank),objective=float(objective),boards=board))
            # Contact images of actual candidates, oriented with the OCR prediction.
            for k,pg in enumerate(board,1):
                im=Image.new('RGB',(1080,1440),'#e5e7eb');draw=ImageDraw.Draw(im)
                for yi,row in enumerate(pg):
                    for xi,ident in enumerate(row):
                        if ident is None:
                            draw.rectangle((xi*180,yi*240,(xi+1)*180-1,(yi+1)*240-1),fill='#b9c9dc');continue
                        r=rs[idx[ident]];a=Image.open(Path(inventory).parent/r['image']).convert('RGB');mask=Image.open(Path(inventory).parent/r['mask']).convert('L')
                        aa=np.array(a);aa[np.array(mask)<128]=0;a=Image.fromarray(aa)
                        if ori[ident]:a=a.rotate(180)
                        a=a.resize((180,240));im.paste(a,(xi*180,yi*240))
                im.save(out/f'{g}_w{arm}_r{rank}_p{k}.png')
    (out/'layouts.json').write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('inventory');p.add_argument('predictions');p.add_argument('ocr');p.add_argument('out');p.add_argument('exe');p.add_argument('--steps',type=int,default=40000);p.add_argument('--rounds',type=int,default=5);a=p.parse_args()
    run(a.inventory,a.predictions,a.ocr,a.out,a.exe,a.steps,a.rounds)
