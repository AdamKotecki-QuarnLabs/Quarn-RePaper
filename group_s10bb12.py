"""Exploratory equal-evaluation-budget local search; no reference key."""
import argparse,json,io,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from transfer_s10bb11 import objective
SEED=2026121912
ARMS=('single','group','mixed')
def proposal(g,rng,kind):
    h,w=g.shape;q=g.copy()
    if kind=='single':
        i,j=rng.choice(g.size,2,replace=False);q.flat[i],q.flat[j]=q.flat[j],q.flat[i];return q
    mode=int(rng.integers(4))
    if mode==0 and h>1:
        i,j=rng.choice(h,2,replace=False);q[[i,j]]=q[[j,i]]
    elif mode==1 and w>1:
        i,j=rng.choice(w,2,replace=False);q[:,[i,j]]=q[:,[j,i]]
    elif mode==2:
        # Draw matching rectangles with disjoint support; invalid proposals consume budget.
        a=int(rng.integers(1,min(4,h)+1));b=int(rng.integers(1,min(6,w)+1))
        y,x=int(rng.integers(h-a+1)),int(rng.integers(w-b+1))
        Y,X=int(rng.integers(h-a+1)),int(rng.integers(w-b+1))
        if y+a<=Y or Y+a<=y or x+b<=X or X+b<=x:
            u=q[y:y+a,x:x+b].copy();q[y:y+a,x:x+b]=q[Y:Y+a,X:X+b];q[Y:Y+a,X:X+b]=u
    else:
        if rng.integers(2) and w>1:
            i=int(rng.integers(h));q[i]=np.roll(q[i],int(rng.integers(1,w)))
        elif h>1:
            i=int(rng.integers(w));q[:,i]=np.roll(q[:,i],int(rng.integers(1,h)))
    return q
def optimize(g,H,V,seed,arm,steps=6000):
    rng=np.random.default_rng(seed);g=g.copy();score=objective(g,H,V);n=0;noop=0;kind_counts={'single':0,'group':0}
    for _ in range(steps):
        kind=arm if arm!='mixed' else ('single' if rng.random()<.5 else 'group')
        kind_counts[kind]+=1
        q=proposal(g,rng,kind);noop+=int(np.array_equal(g,q))
        val=objective(q,H,V)
        if val<score-1e-12:g,score=q,val;n+=1
    return g,dict(cost=score,accepted=n,noop=noop,evaluations=steps,kinds=kind_counts)
def ocr_score(images,grid):
    im=images[grid].transpose(0,2,1,3).reshape(grid.shape[0]*images.shape[1],grid.shape[1]*images.shape[2])
    raw=io.BytesIO();Image.fromarray(im).save(raw,format='PNG')
    r=subprocess.run(['tesseract','stdin','stdout','-l','eng','--psm','6','tsv'],input=raw.getvalue(),capture_output=True,check=True,timeout=60)
    score=0.;chars=0;words=0
    for line in r.stdout.decode('utf-8',errors='replace').splitlines()[1:]:
        cols=line.split('\t',11)
        if len(cols)!=12:continue
        c=sum(ch.isascii() and ch.isalpha() for ch in cols[11]);confidence=float(cols[10])
        if c>=2 and confidence>=0:score+=c*confidence/100;chars+=c;words+=1
    return dict(score=score,chars=chars,words=words)
def predict(prior,images,out,ocr=False):
    z=np.load(prior,allow_pickle=False);H,V=z['right'],z['down'];parents=z['refined']
    output={};meta={}
    for arm in ARMS:
        outrows=[optimize(g,H,V,SEED+i,arm) for i,g in enumerate(parents)]
        outrows.sort(key=lambda t:(t[1]['cost'],tuple(t[0].flat)))
        # Retain exactly up to 3 distinct full layouts; no ground-truth inspection.
        seen=set();rows=[]
        for q,m in outrows:
            key=tuple(q.flat)
            if key not in seen:seen.add(key);rows.append((q,m))
        output[arm]=np.stack([r[0] for r in rows]);meta[arm]=[r[1] for r in rows]
    if ocr:
        a=np.load(images,allow_pickle=False)['images']
        meta['ocr']={k:[ocr_score(a,g) for g in output[k]] for k in ARMS}
        meta['ocr_selected']=max(((k,i) for k in ARMS for i in range(len(output[k]))),key=lambda p:meta['ocr'][p[0]][p[1]]['score'])
    np.savez_compressed(out,**output)
    out.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('prior','images','out'):p.add_argument(n,type=Path)
    p.add_argument('--ocr',action='store_true');a=p.parse_args();predict(a.prior,a.images,a.out,a.ocr)
