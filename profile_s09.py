"""Fit geometry only. Existing region IDs are never given to the generator."""
from pathlib import Path
import numpy as np
from ends_s08l2 import parts
import sys, zipfile, io, json
from freeze_s08i import verify
from darpa_s03 import audit

OUT=Path(__file__).parent/'docs/S09'
NAMES=['width','length','side_rms','tip_span']
def metrics(m):
    m=m.astype(bool)
    y,x=np.nonzero(m)
    m=m[y.min():y.max()+1,x.min():x.max()+1]
    core=m[28:-28]
    edges=[core.argmax(1),m.shape[1]-1-core[:,::-1].argmax(1)]
    xx=np.arange(len(core))
    sides=[np.std(v-np.polyval(np.polyfit(xx,v,1),xx)) for v in edges]
    mid=int(round(float(np.median((edges[0]+edges[1])/2))))
    center=m[:,mid-29:mid+30]
    if center.shape[1]!=59 or not center.any(0).all():
        raise ValueError('incomplete middle')
    tips=[np.ptp(np.percentile(v.argmax(0),[5,95])) for v in (center,center[::-1])]
    return np.array([np.median(core.sum(1)),len(m),np.mean(sides),np.mean(tips)])

def source(folder,control):
    audit(folder/'darpa.png')
    for k,img in parts(folder):
        if len(img)>360 and (int(k[1:])%4==0)==control:
            yield k,metrics(img[:,:,3])

def fit(folder,archive):
    verify(archive)
    with zipfile.ZipFile(archive) as z:
        w=[np.median((np.load(io.BytesIO(z.read(f)),allow_pickle=False)>0)[100:-100].sum(1))
           for f in z.namelist() if f.startswith('datasets/D2/mechanical/') and '/masks/' in f and f.endswith('.npy')]
        assert len(w)==507
    train=dict(source(folder,False))
    v=np.stack(list(train.values()))
    print(len(v),np.percentile(v,[10,25,50,75,90],axis=0))
    def dist(x):
        return [round(float(y)*25.4/400,5) for y in np.percentile(x,[10,25,50,75,90])]
    config={k:dist(x) for k,x in zip(NAMES,v.T)}
    config.update(d2_width=round(float(np.median(w))*25.4/300,5),train_ids=list(train))
    (OUT/'fit.json').write_text(json.dumps(config,indent=2)+'\n')

if __name__=='__main__':
    fit(Path(sys.argv[1]),sys.argv[2])
