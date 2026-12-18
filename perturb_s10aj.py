"""Frozen long-contact pixel evidence and shift controls."""
import argparse,math
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from geometry_s10ac import paper
from reciprocal_s10ab import load,write,digest,reference,hit
OFFSETS=(0,-6,6,-12,12,-61,61,-123,123)
FEATURES=('line','ink','contour','equal')
def side(im,right):
    m=paper(im);valid=m.sum(1)>46
    edge=(im.shape[1]-1-m[:,::-1].argmax(1)) if right else m.argmax(1)
    x=edge[:,None]+(-1 if right else 1)*np.arange(2,11)[None,:]
    x=x.clip(0,im.shape[1]-1);y=np.arange(len(im))[:,None]
    r=im[y,x,2].astype(float);g=im[y,x,1].astype(float);v=m[y,x]
    line=(np.clip((216-r)/100,0,1)*(g>118)*v).sum(1)/np.maximum(1,v.sum(1))
    ink=(np.clip((145-g)/100,0,1)*v).sum(1)/np.maximum(1,v.sum(1))
    return valid,edge.astype(float),gaussian_filter1d(line,1.3),gaussian_filter1d(ink,1.3)
def correlation(x,y):
    a=x-x.mean();b=y-y.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    return float((1+np.clip(a@b/den,-1,1))/2) if den>1e-8 else 0.
def score(a,b,lag,min_rows=100):
    i=np.arange(max(0,lag),min(len(a[0]),len(b[0])+lag));j=i-lag
    ok=a[0][i]&b[0][j];i=i[ok];j=j[ok];n=len(i)
    if n<min_rows:return None
    line=correlation(a[2][i],b[2][j])
    x,y=a[3][i],b[3][j];ink=float(2*x@y/(x@x+y@y+1e-8))
    d=a[1][i]-b[1][j];contour=float(np.exp(-np.mean(np.abs(d-np.median(d)))/4))
    return dict(n=n,line=line,ink=ink,contour=contour,equal=(line+ink+contour)/3)
def measure(a,b,lag):
    x=score(a,b,lag)
    if x is None:return None
    p={str(k):score(a,b,lag+k,max(100,math.ceil(.6*x['n']))) for k in OFFSETS};m={}
    for f in FEATURES:
        local=[p[str(k)][f] for k in OFFSETS[:5] if p[str(k)] is not None]
        remote=[p[str(k)][f] for k in OFFSETS[5:] if p[str(k)] is not None]
        m[f]=max(local)-max(remote) if remote else None
    return dict(shifts=p,margin=m)
def generate(src,ac,out):
    for line in (src/'frozen.sha256').read_text().splitlines():
        h,n=line.split();assert digest(src/n)==h
    h=next(l.split()[0] for l in (ac/'pre.sha256').read_text().splitlines() if l.endswith('rectified_cv.npz'))
    assert digest(ac/'rectified_cv.npz')==h
    with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    L=[side(im,False) for im in imgs];R=[side(im,True) for im in imgs];pred={}
    for i,rs in load(src/'edges.json').items():
        pred[i]=[dict(dst=j,lag=l,score=s,rank=r,evidence=measure(R[int(i)],L[j],l)) for j,l,s,r in rs]
    write(out/'predictions.json',pred);(out/'frozen.sha256').write_text(f"{digest(out/'predictions.json')}  predictions.json\n")
def feature(g,mode):
    if mode=='baseline':return -g['rank']
    e=g['evidence']
    if e is None:return -1e9
    f=mode.removeprefix('margin_');v=e['margin'][f] if mode.startswith('margin_') else e['shifts']['0'][f]
    return v if v is not None else -1e9
def assess(repo,out,ah):
    h,n=(out/'frozen.sha256').read_text().split();assert digest(out/n)==h
    pred=load(out/n);ref=reference(repo/'docs/S09h/directions.csv')
    modes=['baseline',*FEATURES,*['margin_'+f for f in FEATURES]];summary={}
    for mode in modes:
        d={'top1':0,'top3':0,'top12':0,'directions12':0}
        for i,rr in ref.items():
            rs=sorted(pred.get(str(i),[]),key=lambda g:(-feature(g,mode),g['rank']))
            for k in (1,3,12):d['top'+str(k)]+=any(hit(g,rr) for g in rs[:k])
            d['directions12']+=len(set().union(*(hit(g,rr) for g in rs)))
        summary[mode]=d
    known=[g for i,rs in pred.items() for g in rs if hit(g,ref.get(int(i),[]))]
    shifts={}
    for f in FEATURES:
        a=[]
        for g in known:
            e=g['evidence']
            if e is None:continue
            base=e['shifts']['0'][f];remote=[e['shifts'][str(k)][f] for k in OFFSETS[5:] if e['shifts'][str(k)] is not None]
            if remote:a.append((base,max(remote),e['margin'][f]))
        shifts[f]=dict(n=len(a),nominal_beats_all=sum(x>y for x,y,z in a),local_beats_all=sum(z>0 for x,y,z in a),median_margin=float(np.median([z for x,y,z in a])) if a else None)
    lookup={(int(i),g['dst'],g['lag']):g for i,rs in pred.items() for g in rs}
    diag=[]
    for case,r in load(ah/'mapping.json').items():
        gs=[lookup[(g['ids'][g['anchor']],g['ids'][4],g['lag'])] for g in r['options']]
        diag.append(dict(case=case,options=[{m:feature(g,m) for m in modes} for g in gs]))
    write(out/'diagnostic.json',diag);res=dict(rank=summary,shift=shifts,known_candidates=len(known),n=sum(map(len,pred.values())),scored=sum(g['evidence'] is not None for rs in pred.values() for g in rs))
    write(out/'summary.json',res);print(res)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action');a.add_argument('paths',nargs='+',type=Path);p=a.parse_args();(generate if p.action=='generate' else assess)(*p.paths)
