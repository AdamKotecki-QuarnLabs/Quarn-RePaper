"""Exploratory balanced C graph/text split followed by two independent page searches."""
import argparse,csv,json,subprocess
from pathlib import Path
import numpy as np
from feedback_s10e import matrices,split_probe,render,read
def run(inventory,pred,ocr,out,exe,steps=20000,rounds=2):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    inv=[r for r in read(inventory) if r['group']=='C'];ids=[r['id'] for r in inv];ix={i:k for k,i in enumerate(ids)}
    oc=read(ocr);ori={r['id']:int(r['ori']) for r in oc};txt={r['id']:r['text'+r['ori']] for r in oc}
    H,V=matrices(ids,[r for r in read(pred) if r['group']=='C']);clusters=split_probe(ids,H,V,txt)
    boards=[];total=0
    for p,cl in enumerate(clusters):
        ii=[ix[i] for i in cl]+[len(ids)];sub=[m[np.ix_(ii,ii)] for m in (H,V)];n=len(cl)
        inp=out/f'{p}.in';states=out/f'{p}.states'
        with inp.open('w') as f:
            f.write(f'{n} 1 {steps} {rounds} {7103+p}\n')
            for m in sub:np.savetxt(f,m,fmt='%.8f')
        subprocess.run([str(Path(exe).resolve()),str(inp),str(states),str(out/f'{p}.log.csv')],check=True)
        l=next(x for x in states.read_text().splitlines() if x.startswith('3 1 '));arm,rank,obj,*flat=l.split();total+=float(obj)
        b=np.array([len(ids) if int(i)==n else ix[cl[int(i)]] for i in flat]).reshape(6,6);boards.append(b)
    b=np.array(boards);render(b,ids,inv,ori,Path(inventory).parent,out/'C_split')
    result=[dict(group='C',arm=6,rank=1,objective=total,boards=[[[None if i==len(ids) else ids[i] for i in row] for row in page] for page in b])]
    (out/'layouts.json').write_text(json.dumps(result,indent=2));(out/'clusters.json').write_text(json.dumps(clusters,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','out','exe']:p.add_argument(k)
    a=p.parse_args();run(**vars(a))
