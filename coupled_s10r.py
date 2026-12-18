"""Blind paired position and membership search. Evaluation is separate."""
import argparse,json,subprocess
from pathlib import Path
import numpy as np
from signed_s10q import duplicate
from feedback_s10e import read,matrices,render,valid
from local_s10f import tile_images
from global_s10h import record
from evaluate_s10c import evaluate
from physical_s10a import load_key
def pair_candidates(D):
    # Disjoint greedy matching for proposals only. No hard constraints in objective.
    ii,jj=np.triu_indices(len(D),1);order=sorted(zip(ii,jj),key=lambda p:(-D[p],p))
    chosen=[];used=set()
    for i,j in order:
        if D[i,j]<=.65:break
        if i not in used and j not in used:chosen.append((int(i),int(j)));used.update((i,j))
    return chosen
def predict(work,exe,out,steps=40000):
    p=Path(work);o=Path(out);o.mkdir(parents=True,exist_ok=True)
    inv=[r for r in read(p/'blind/inventory.csv') if r['group']=='C'];ids=[r['id'] for r in inv];n=len(ids)
    assert n==64
    H,V=matrices(ids,[r for r in read(p/'predictions.csv') if r['group']=='C'])
    ori={r['id']:int(r['ori']) for r in read(p/'ocr_orientation.csv')}
    tiles=tile_images(inv,ori,p/'blind')
    D=duplicate([tiles[i] for i in range(n)]);pairs=pair_candidates(D);R=np.zeros((n+1,n+1));R[:n,:n]=np.clip((D-.65)/.35,0,1)
    np.savez_compressed(o/'evidence.npz',ids=ids,duplicate=D,H=H,V=V,R=R)
    (o/'pairs.json').write_text(json.dumps([[ids[i],ids[j]] for i,j in pairs],indent=2))
    results=[];trace=[]
    for arm in range(3):
        path=o/f'arm{arm}.in';states=o/f'arm{arm}.states'
        with path.open('w') as f:
            f.write(f'{n} 61381 {steps} {arm}\n')
            for mat in (H,V,R):np.savetxt(f,mat,fmt='%.8f')
            f.write(str(len(pairs))+'\n')
            for i,j in pairs:f.write(f'{i} {j}\n')
        subprocess.run([str(Path(exe).resolve()),str(path),str(states)],check=True)
        for line in states.read_text().splitlines():
            kind,roundno,k,v,g,geom,align,score,*xs=line.split();b=np.array(xs,int).reshape(2,6,6);valid(b,n)
            meta=dict(kind=kind,round=int(roundno),arm=arm,rank=int(k),valid=int(v),guided=int(g),geometry=float(geom),alignment=float(align),score=float(score))
            trace.append(meta)
            if kind=='beam' and int(roundno)==2:
                r=record('C',arm+100,int(k),b,ids,H,V);r.update(meta);r['arm']=arm+100;results.append(r)
                render(b,ids,inv,ori,p/'blind',o/f'arm{arm}_top{k}')
    (o/'trace.json').write_text(json.dumps(trace,indent=2))
    (o/'layouts.json').write_text(json.dumps(results,indent=2))
def score(key,out):
    o=Path(out);layouts=json.loads((o/'layouts.json').read_text());m=evaluate(key,o/'layouts.json')['layouts'];pairs=json.loads((o/'pairs.json').read_text());ks={r['id']:r for r in load_key(key)}
    true=[(a,b) for a,b in pairs if ks[a]['sheet']!=ks[b]['sheet'] and (ks[a]['row'],ks[a]['col'])==(ks[b]['row'],ks[b]['col'])]
    det={'pairs':len(pairs),'true_same_position':len(true),'false':len(pairs)-len(true)}
    for l,row in zip(layouts,m):
        q={a:(p,i,j) for p,b in enumerate(l['boards']) for i,r in enumerate(b) for j,a in enumerate(r) if a}
        row['aligned_candidates']=sum(q[a][0]!=q[b][0] and q[a][1:]==q[b][1:] for a,b in pairs)
        row['aligned_true']=sum(q[a][0]!=q[b][0] and q[a][1:]==q[b][1:] for a,b in true)
        row['alignment_score']=l['alignment'];row['optimization_score']=l['score']
    return dict(detector=det,layouts=m)
if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('predict');p.add_argument('work');p.add_argument('exe');p.add_argument('out');p.add_argument('--steps',type=int,default=40000)
    p=sub.add_parser('score');p.add_argument('key');p.add_argument('out')
    q=vars(a.parse_args());cmd=q.pop('cmd');r=globals()[cmd](**q)
    if cmd=='score':print(json.dumps(r,indent=2))
