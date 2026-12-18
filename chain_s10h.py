"""Conservative chain extension with reciprocal score margin and vertical square evidence."""
import argparse,json,subprocess
from pathlib import Path
from collections import defaultdict
import numpy as np
from chain_s10f import chains
from chain_s10g import extend
from feedback_s10e import read,render,objective
from local_s10f import group_inputs

def cautious(ids,pred,hyp):
    cc=chains(ids,pred);owner={i:k for k,c in enumerate(cc) for i in c}
    rk={(r['from_id'],r['direction'],r['to_id']):int(r['rank']) for r in pred}
    by=defaultdict(list)
    for r in hyp:by[r['hypothesis'],r['from_id'],r['direction']].append((int(r['rank']),r['to_id'],float(r['score'])))
    def margin(a,d,b):
        votes=[]
        for h in range(1,13):
            pair=sorted(by.get((str(h),a,d),[]))
            if len(pair)>=2 and pair[0][1]==b:
                votes.append((pair[1][2]-pair[0][2])/max(abs(pair[1][2]),1e-8))
        return len(votes),float(np.median(votes)) if votes else 0
    def vert(a,b):
        for d,opp in [('DOWN','UP'),('UP','DOWN')]:
            aa=[x for x in ids if rk.get((a,d,x),13)<=3 and rk.get((x,opp,a),13)<=3]
            bb=[x for x in ids if rk.get((b,d,x),13)<=3 and rk.get((x,opp,b),13)<=3]
            if any(rk.get((x,'RIGHT',y),13)<=3 and rk.get((y,'LEFT',x),13)<=3 for x in aa for y in bb if x!=y and x not in (a,b) and y not in (a,b)):return True
        return False
    cand=[]
    for (a,d,b),r in rk.items():
        s=rk.get((b,'LEFT',a),13)
        if d!='RIGHT' or max(r,s)>2:continue
        va,ma=margin(a,'RIGHT',b);vb,mb=margin(b,'LEFT',a)
        if min(va,vb)>=6 and min(ma,mb)>=.08 and vert(a,b):cand.append((-min(ma,mb),-min(va,vb),a,b))
    for _,_,a,b in sorted(cand):
        x,y=owner[a],owner[b]
        if x==y or cc[x][-1]!=a or cc[y][0]!=b or len(cc[x])+len(cc[y])>6:continue
        cc[x]+=cc[y]
        for i in cc[y]:owner[i]=x
        cc[y]=[]
    return [c for c in cc if c]
def run(inventory,pred,ocr,initial,hyp,out,exe):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,initial,'C');n=len(ids);ix={i:k for k,i in enumerate(ids)}
    pp=[r for r in read(pred) if r['group']=='C'];hh=[r for r in read(hyp) if r['group']=='C']
    sets={'base':chains(ids,pp),'top3':extend(ids,pp),'cautious':cautious(ids,pp,hh)};res=[]
    for arm,(name,cc) in enumerate(sets.items(),25):
        h=H.copy()
        for c in cc:
            for a,z in zip(c,c[1:]):h[ix[a],ix[z]]+=2.
        inp=out/f'{arm}.in';states=out/f'{arm}.states'
        with inp.open('w') as f:
            f.write(f'{n} 2 40000 2 6105\n')
            for m in (h,V):np.savetxt(f,m,fmt='%.8f')
        subprocess.run([str(Path(exe).resolve()),str(inp),str(states),str(out/f'{arm}.log.csv')],check=True)
        l=next(x for x in states.read_text().splitlines() if x.startswith('3 1 '));_,_,obj,*flat=l.split();board=np.array(flat,dtype=int).reshape(2,6,6)
        render(board,ids,inv,ori,Path(inventory).parent,out/f'C_w{arm}')
        res.append(dict(group='C',arm=arm,rank=1,objective=objective(board,H,V),boards=[[[None if i==n else ids[i] for i in row]for row in page]for page in board]))
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'chains.json').write_text(json.dumps(sets,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','initial','hyp','out','exe']:p.add_argument(k)
    run(**vars(p.parse_args()))
