"""Reissue existing left queries in raw strip coordinates. Do not pass an order to the ranker."""
import sys,gzip,zipfile,json,hashlib
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from extract_s09b import read,verify,index,readstrip,edge
from score_s09c import write
from scipy.ndimage import uniform_filter1d
OUT=Path(__file__).parent/'docs/S09d'
PAD=128

def strip(mask,gray,source_offset=None):
    left=mask.argmax(1);right=mask.shape[1]-1-mask[:,::-1].argmax(1)
    rows=np.flatnonzero(mask.any(1)&(right-left>=24))[100:-100]
    slope,bias=np.polyfit(rows,(left[rows]+right[rows])/2,1)
    w=float(np.median(right[rows]-left[rows]+1))
    # Rotation about the observed strip center, independent of all other strips.
    theta=np.arctan(slope)
    base=-np.sin(theta)*(bias+slope*len(mask)/2)+(1-np.cos(theta))*len(mask)/2
    geo=dict(start=0.,width=w,affine=[[0],[0,0,float(base+PAD)]])
    profiles,valid=edge(mask,gray,geo,len(mask)+2*PAD)
    raw=np.stack((left,right)).astype('d')
    return np.stack(profiles),valid,(raw-uniform_filter1d(raw,133,axis=1)).astype('f'),base

def permutation(d,q,count):
    return np.random.default_rng([27613,d,q]).permutation(count)

def page(job):
    archive,work,row,keys,questions=job
    doc=row['doc'];num=int(doc[1:])
    shuffle=permutation(num,0,len(keys))
    where=np.argsort(shuffle)
    with zipfile.ZipFile(archive) as z:
        pieces=[strip(*readstrip(z,keys[k])) for k in shuffle]
    h=np.array([p[2].shape[1] for p in pieces])
    length=h.max()
    arr=np.zeros((len(h),2,4,length+2*PAD))
    valid=np.zeros((len(h),length+2*PAD),bool)
    raw=np.zeros((len(h),2,length),'f')
    for j,(p,v,m,_) in enumerate(pieces):
        arr[j,:,:,:len(v)]=p;valid[j,:len(v)]=v;raw[j,:,:h[j]]=m
    left=[];centers=[];pool=[];key=[]
    for q,r in enumerate(questions,1):
        pos=int(r['pos'])-1
        src=row['order'][pos]-1
        k=where[src];base=pieces[k][3]
        offset=round(row['geometry'][pos]['affine'][1][2]-base)
        center=int(r['y'])-offset
        assert 29<=center<h[k]-29
        candidates=permutation(num,q,len(keys))
        candidates=candidates[candidates!=k]
        assert len(candidates)==int(r['choices'])
        left.append(k);centers.append(center);pool.append(candidates)
        # Evaluation only. Neither this table nor the old candidate order is sent for inference.
        ids=np.random.default_rng([1712,num,pos,int(r['y'])]).permutation([j for j in range(len(h)) if j!=pos])
        prior=[row['order'][i]-1 for i in ids]
        perm=[prior.index(shuffle[c]) for c in candidates]
        key.append(dict(doc=doc,pos=pos+1,y=r['y'],raw_y=center,source=src+1,
                    old_slots=' '.join(map(str,perm)),old_target=row['order'][pos+1],
                    right_ids=' '.join(str(shuffle[c]+1) for c in candidates)))
    np.savez_compressed(work/'anonymous'/f'{num:03d}.npz',profiles=arr,valid=valid,raw=raw,height=h,
                        left=left,centers=centers,pool=pool)
    return key

def run(archive,work):
    verify(archive)
    (work/'anonymous').mkdir(parents=True,exist_ok=True)
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:geo=json.load(f)
    with zipfile.ZipFile(archive) as z:lookup={d:k for d,k,_ in index(z,'D3')}
    windows={}
    for r in read(OUT.parent/'S09a/d3_ranks.csv'):windows.setdefault(r['doc'],[]).append(r)
    jobs=[(archive,work,r,lookup[r['doc']],windows[r['doc']]) for r in geo if r['group']=='D3' and r['doc'] in windows]
    with ProcessPoolExecutor(4) as executor:
        result=[r for seq in executor.map(page,jobs) for r in seq]
    assert len(result)==1045
    write(work/'key.csv',result)
    print(len(result),len(jobs))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
