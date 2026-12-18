"""Soft nonlocal row context and margins during matched search, with explicit missing-data neutrality."""
import argparse,json,subprocess
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from signed_s10q import duplicate
from feedback_s10e import read,matrices,render,valid
from local_s10f import tile_images
from retention_s10k import feature_matrix
from global_s10h import record
from evaluate_s10c import evaluate
def cues(tiles,n):
    # All tiles are observed; index n denotes a missing fragment, never blank paper.
    ink=np.stack([(np.asarray(tiles[i].convert('L'))[4:-4,4:-4]<128)&(np.asarray(tiles[i].convert('L'))[4:-4,4:-4]>4) for i in range(n)])
    reliable=(ink.sum((1,2))>=60)
    p=gaussian_filter1d(ink.mean(2),2,axis=1);p=p-p.mean(1,keepdims=True)
    norm=np.linalg.norm(p,axis=1);reliable &= norm>.04
    p=p/np.maximum(norm[:,None],1e-8)
    P=np.zeros((n+1,n+1));P[:n,:n]=(p@p.T)*np.outer(reliable,reliable)
    np.fill_diagonal(P,0)
    # A missing tile has no border evidence; observed blank paper also abstains (conservative).
    F=4*(feature_matrix(tiles,n)-.5)
    F[:n][~reliable]=0;F[n]=0
    return F,P,reliable
def band_score(b,P):
    return float(sum(P[b[:,:,i],b[:,:,j]].sum() for i in range(6) for j in range(i+2,6)))
def predict(work,exe,out,steps=40000):
    p=Path(work);o=Path(out);o.mkdir(parents=True,exist_ok=True)
    inv=[r for r in read(p/'blind/inventory.csv') if r['group']=='C'];ids=[r['id'] for r in inv];n=len(ids)
    assert n==64
    H,V=matrices(ids,[r for r in read(p/'predictions.csv') if r['group']=='C'])
    ori={r['id']:int(r['ori']) for r in read(p/'ocr_orientation.csv')}
    tiles=tile_images(inv,ori,p/'blind')
    D=duplicate([tiles[i] for i in range(n)]);R=np.zeros((n+1,n+1));R[:n,:n]=np.clip((D-.65)/.35,0,1)
    F,P,reliable=cues(tiles,n)
    np.savez_compressed(o/'evidence.npz',ids=ids,duplicate=D,H=H,V=V,R=R,F=F,P=P,reliable=reliable)
    results=[];trace=[]
    for arm in range(3):
        path=o/f'arm{arm}.in';states=o/f'arm{arm}.states'
        with path.open('w') as f:
            f.write(f'{n} 61421 {steps} {arm}\n')
            for mat in (H,V,R,F,P):np.savetxt(f,mat,fmt='%.8f')
        subprocess.run([str(Path(exe).resolve()),str(path),str(states)],check=True)
        for line in states.read_text().splitlines():
            kind,roundno,k,v,geom,align,border,band,score,*xs=line.split();b=np.array(xs,int).reshape(2,6,6);valid(b,n)
            meta=dict(kind=kind,round=int(roundno),arm=arm,rank=int(k),valid=int(v),geometry=float(geom),alignment=float(align),border=float(border),band=float(band),score=float(score))
            trace.append(meta)
            if kind=='beam' and int(roundno)==2:
                r=record('C',arm+120,int(k),b,ids,H,V);r.update(meta);r['arm']=arm+120;results.append(r)
                render(b,ids,inv,ori,p/'blind',o/f'arm{arm}_top{k}')
    (o/'trace.json').write_text(json.dumps(trace,indent=2));(o/'layouts.json').write_text(json.dumps(results,indent=2))
def score(key,out):
    o=Path(out);m=evaluate(key,o/'layouts.json')['layouts'];ls=json.loads((o/'layouts.json').read_text())
    for r,l in zip(m,ls):r.update({k:l[k] for k in ('geometry','alignment','border','band','score')})
    z=np.load(o/'evidence.npz',allow_pickle=False)
    return dict(observed_reliable=int(z['reliable'].sum()),layouts=m)
if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('predict');[p.add_argument(k) for k in ('work','exe','out')];p.add_argument('--steps',type=int,default=40000)
    p=sub.add_parser('score');p.add_argument('key');p.add_argument('out')
    q=vars(a.parse_args());cmd=q.pop('cmd');r=globals()[cmd](**q)
    if cmd=='score':print(json.dumps(r,indent=2))
