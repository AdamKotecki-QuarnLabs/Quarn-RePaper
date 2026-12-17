"""Measure registered strips only. Do not read originals or truth for inference."""
import gzip,json,sys,zipfile,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter1d
from extract_s09b import edge,verify,index,readstrip,read
OUT=Path(__file__).parent/'docs/S09c'
SHIFTS=(-6,-3,0,3,6)
CENTERS=(0,-59,59,-118,118)

def page(job):
    archive,folder,row,keys,cand=job
    d=row['doc']
    with np.load(folder/('D3_'+d+'.npz')) as z:
        h=int(z['shape'][0])
    with zipfile.ZipFile(archive) as z:
        sides=[edge(*readstrip(z,keys[k-1]),geo,h) for k,geo in zip(row['order'],row['geometry'])]
    out=[]
    for r in cand:
        pos,y=int(r['pos'])-1,int(r['y'])
        ok=[i for i,(_,v) in enumerate(sides) if i!=pos and v[y-29:y+30].all()]
        ids=np.random.default_rng([1712,int(d[1:]),pos,y]).permutation(ok)
        assert len(ids)==int(r['choices']) and sides[pos][1][y-29:y+30].all()
        def crop(i,k):
            # Outside the available rows use invalid values, never feed them to a network.
            sl=np.arange(y-153,y+154)
            p=sides[i][0][k][:,sl.clip(0,h-1)].astype('d')
            p[:,(sl<0)|(sl>=h)|~sides[i][1][sl.clip(0,h-1)]]=np.nan
            return p
        out.append((d,pos+1,y,crop(pos,1),np.stack([crop(i,0) for i in ids])))
    return out

def extract(archive,folder,work):
    verify(archive)
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:
        geo=json.load(f)
    with zipfile.ZipFile(archive) as z:
        lookup={d:k for d,k,_ in index(z,'D3')}
    ref=read(OUT.parent/'S09a/d3_ranks.csv')
    windows={}
    for r in ref:
        windows.setdefault(r['doc'],[]).append(r)
    jobs=[(archive,folder,r,lookup[r['doc']],windows[r['doc']]) for r in geo if r['group']=='D3' and r['doc'] in windows]
    with ProcessPoolExecutor(4) as pool:
        result=[p for seq in pool.map(page,jobs) for p in seq]
    assert [(d,p,y) for d,p,y,*_ in result]==[(r['doc'],int(r['pos']),int(r['y'])) for r in ref]
    np.savez(work/'strips.npz',left=np.stack([r[3] for r in result]),right=np.concatenate([r[4] for r in result]),
             counts=np.array([len(r[4]) for r in result]))

def window(x,dy):
    p=x[:,:,124+dy:183+dy].copy()
    q=gaussian_filter1d(p[:,0],1,axis=-1)
    p[:,0]=q-q.mean(1,keepdims=True)
    return p.astype('f')

if __name__=='__main__':
    extract(*map(Path,sys.argv[1:]))
