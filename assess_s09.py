"""Engineering checks only, using the key. No page is reconstructed blind here."""
from pathlib import Path
import numpy as np
from scipy.stats import wasserstein_distance
from profile_s09 import metrics,source,OUT,NAMES
from ends_s08l2 import straighten
from shred_s09 import partition,pieces,export
from PIL import Image
import io,zipfile,sys,csv,json
from freeze_s08i import verify

def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def geometry(folder):
    control=dict(source(folder,True))
    assert set(control).isdisjoint(json.loads((OUT/'fit.json').read_text())['train_ids'])
    result=[]
    records=[]
    def add(key,group,seed,vals):
        records.append(dict(group=group,seed=seed,region=key,
                           **{name:round(float(v)*.0635,6) for name,v in zip(NAMES,vals)}))
    for k,v in control.items():
        add(k,'physical','',v)
    observed=np.stack(list(control.values()))*.0635
    for straight in [True,False]:
        mode='rectangles' if straight else 'profile'
        sims=[]
        rejected=0
        for seed in range(110,115):
            h,w=2600,2100
            labels=partition((h,w),'darpa',400,seed,straight)
            for k,x,y,m in pieces(labels):
                if not x or not y or x+m.shape[1]==w or y+m.shape[0]==h:
                    continue
                if m.sum()<2:
                    rejected+=1
                    continue
                rgba=np.zeros((*m.shape,4),np.uint8)
                rgba[:,:,3]=m*255
                a=straighten(rgba)
                if a is None or len(a)<=360:
                    rejected+=1
                    continue
                v=metrics(a[:,:,3])
                sims.append(v)
                add(k,mode,seed,v)
        values=np.stack(sims)*.0635
        for name,real,pred in zip(NAMES,observed.T,values.T):
            result.append(dict(group=mode,metric=name,control_n=len(real),sim_n=len(pred),
                               excluded=rejected,control_median=round(float(np.median(real)),5),
                               sim_median=round(float(np.median(pred)),5),
                               distance_mm=round(float(wasserstein_distance(real,pred)),5)))
    save('metrics.csv',result)
    save('shapes.csv',records)

def page(archive,out):
    verify(archive)
    with zipfile.ZipFile(archive) as z:
        im=np.array(Image.open(io.BytesIO(z.read('datasets/D2/integral/D001.TIF'))).convert('RGB'))
    result=[]
    for profile in ['d2','cross38','micro12','darpa']:
        for mode,chip,missing,scan in [('clean',0,0,False),('damage',.15,.04,False),('scan',.15,.04,True)]:
            run=out/(profile+'_'+mode)
            stats=export(im,run,profile,300,42,False,.6,chip,missing,scan)
            result.append(dict(profile=profile,mode=mode,**stats))
            print(result[-1],flush=True)
    save('audit.csv',result)

if __name__=='__main__':
    if sys.argv[1]=='geometry':
        geometry(Path(sys.argv[2]))
    else:
        page(sys.argv[2],Path(sys.argv[3]))
