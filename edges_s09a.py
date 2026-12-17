"""Reproduce the selection from S09. No images or ink in the geometric scores."""
import csv,json,sys
from pathlib import Path
import numpy as np
from scipy.stats import wasserstein_distance
from ends_s08l2 import parts,straighten
from profile_s09 import metrics
from shred_s09 import partition,pieces,PROFILES,contacts,FIT
from darpa_s03 import audit
OUT=Path(__file__).parent/'docs/S09a'

def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))

def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def simulation(seed,subset=False,size=(2600,2100)):
    h,w=size
    lab=partition((h,w),'darpa',400,seed)
    data={};centers={};horizontal={}
    for k,x,y,m in pieces(lab):
        if subset and (not x or not y or x+m.shape[1]==w or y+m.shape[0]==h):
            continue
        if len(m)<92 or m.sum()<2:
            continue
        a=np.zeros((*m.shape,4),'uint8')
        a[:,:,3]=m*255
        img=straighten(a)
        if img is not None and (not subset or len(img)>360):
            data[k]=img
            centers[k]=y+len(m)/2
            horizontal[k]=x+m.shape[1]/2
    if subset:
        return data,[]
    pairs=[(u,v) for axis,u,v,n in contacts(lab) if axis=='y' and n>=45
           and u in data and v in data and centers[v]-centers[u]>300 and abs(horizontal[v]-horizontal[u])<30]
    assert len(set(u for u,v in pairs))==len(pairs)==len(set(v for u,v in pairs))
    return data,pairs

def residual(x):
    i=np.arange(x.shape[-1])
    slope=(x@(i-i.mean()))/np.sum((i-i.mean())**2)
    return x-x.mean(1)[:,None]-slope[:,None]*(i-i.mean()),slope

def features(m):
    m=m.astype(bool)
    y,x=m.nonzero()
    m=m[y.min():y.max()+1,x.min():x.max()+1]
    core=m[28:-28]
    edges=np.array([core.argmax(1),m.shape[1]-1-core[:,::-1].argmax(1)])
    mid=int(round(float(np.median(edges.mean(0)))))
    center=m[:,mid-29:mid+30]
    assert center.shape[1]==59 and center.any(0).all()
    tips=np.array([center.argmax(0),center[::-1].argmax(0)])
    side,_=residual(edges)
    step=np.diff(edges,axis=1)
    def inc(p,k):
        return np.mean(np.abs(p[:,k:]-p[:,:-k]))*25.4/400
    def corr(a,b):
        return (a@b)/max(1.e-9,np.linalg.norm(a)*np.linalg.norm(b))
    return dict(width=np.median(core.sum(1))*.0635,length=len(m)*.0635,
                side1=inc(side,1),side8=inc(side,8),side32=inc(side,32),
                reversals=np.mean(step[:,1:]*step[:,:-1]<0),correlation=corr(*side),
                tip1=inc(tips,1),tip8=inc(tips,8),slope=np.mean(abs(residual(tips)[1])))

def compare(folder):
    audit(folder/'darpa.png')
    prev=read(OUT.parent/'S09/shapes.csv')
    old={(r['seed'],r['region']):r for r in prev if r['group']!='rectangles'}
    rows=[]
    def add(mode,seed,k,m):
        f=features(m)
        if mode!='matched':
            ref=old[str(seed),str(k)]
            assert np.allclose([f['width'],f['length']],[float(ref['width']),float(ref['length'])],atol=1.e-6)
        rows.append(dict(mode=mode,seed=seed,region=k,**{a:round(float(b),7) for a,b in f.items()}))
    for k,a in parts(folder):
        if len(a)>360 and int(k[1:])%4==0:
            assert k not in FIT['train_ids']
            add('real','',k,a[:,:,3])
    for seed in range(110,115):
        data,_=simulation(seed,True)
        for k,a in data.items():
            m=a[:,:,3]>0
            add('profile',seed,k,m)
            width,height=metrics(m)[:2]
            add('matched',seed,k,np.ones((int(height),round(width)),bool))
    assert len(rows)==43+2*727
    save('features.csv',rows)
    summary=[]
    for key in list(rows[0])[3:]:
        real,matched,sim=[np.array([r[key] for r in rows if r['mode']==mode])
                           for mode in ('real','matched','profile')]
        summary.append(dict(feature=key,physical=np.median(real),matched=np.median(matched),
                            profile=np.median(sim),gap_matched=round(wasserstein_distance(real,matched),7),
                            gap_profile=round(wasserstein_distance(real,sim),7)))
    save('summary.csv',summary)

def dust():
    rows=[]
    for mode in PROFILES:
        for angle in [0.,.6]:
            lab=partition((3300,2520),mode,300,42,angle=angle)
            area=np.bincount(lab.ravel())[1:]
            frame=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])
            s=area<(300/25.4)**2
            edge=np.isin(np.arange(1,len(area)+1),frame)
            rows.append(dict(mode=mode,angle=angle,total=len(area),tiny=s.sum(),on_frame=(edge&s).sum(),
                             inside=(~edge&s).sum(),one_pixel=(area==1).sum(),tiny_area_px=area[s].sum(),
                             total_area_px=area.sum()))
    save('dust.csv',rows)

if __name__=='__main__':
    compare(Path(sys.argv[1]))
    dust()
