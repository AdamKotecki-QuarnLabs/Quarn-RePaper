"""Extend accepted horizontal paths via mutual rankings; soft evidence, no partition."""
import argparse,json,subprocess
from pathlib import Path
from chain_s10f import chains
from local_s10f import group_inputs
from feedback_s10e import read,render,objective
import numpy as np

def extend(ids,pred,maxrank=3):
    cc=chains(ids,pred);owner={i:k for k,c in enumerate(cc) for i in c}
    rk={(r['from_id'],r['direction'],r['to_id']):int(r['rank']) for r in pred}
    candidates=[]
    for (a,d,b),r in rk.items():
        s=rk.get((b,'LEFT',a),13)
        if d=='RIGHT' and max(r,s)<=maxrank:candidates.append((r+s,max(r,s),a,b))
    for _,_,a,b in sorted(candidates):
        x,y=owner[a],owner[b]
        if x==y or cc[x][-1]!=a or cc[y][0]!=b or len(cc[x])+len(cc[y])>6:continue
        cc[x]+=cc[y]
        for i in cc[y]:owner[i]=x
        cc[y]=[]
    return [c for c in cc if c]

def run(inventory,pred,ocr,layouts,out,exe,steps=40000,rounds=2):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,layouts,'C');n=len(ids);ix={i:k for k,i in enumerate(ids)}
    pp=[r for r in read(pred) if r['group']=='C'];base=chains(ids,pp);extended=extend(ids,pp)
    res=[]
    for arm,cc in [(16,base),(17,extended)]:
        h=H.copy()
        for c in cc:
            for a,z in zip(c,c[1:]):h[ix[a],ix[z]]+=2.
        inp=out/f'{arm}.in';states=out/f'{arm}.states'
        with inp.open('w') as f:
            f.write(f'{n} 2 {steps} {rounds} 6105\n')
            for m in (h,V):np.savetxt(f,m,fmt='%.8f')
        subprocess.run([str(Path(exe).resolve()),str(inp),str(states),str(out/f'{arm}.log.csv')],check=True)
        l=next(x for x in states.read_text().splitlines() if x.startswith('3 1 '));_,_,obj,*flat=l.split()
        board=np.array(flat,dtype=int).reshape(2,6,6)
        render(board,ids,inv,ori,Path(inventory).parent,out/f'C_w{arm}')
        res.append(dict(group='C',arm=arm,rank=1,objective=objective(board,H,V),bonus_objective=float(obj),boards=[[[None if i==n else ids[i] for i in row]for row in page]for page in board]))
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'chains.json').write_text(json.dumps({'base':base,'extended':extended},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','layouts','out','exe']:p.add_argument(k)
    run(**vars(p.parse_args()))
