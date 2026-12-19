"""New-source physical strip diagnostic; frozen S02 and fixed orthogonal cues."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import fft
from scipy.ndimage import uniform_filter1d
from scipy.stats import rankdata
from run_s02 import profiles, scores, chain

GROUPS={'real1_27':27,'real2_56':56,'real3_39':39}
DIGEST='d00ca3aabff4d099f716cc5f98ac9bef9e841bd2a891f8303e44cd27271ee364'
METHODS=('shape','ink','combined','stroke','paper','fusion','fusion_paper')
def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,data): Path(path).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
def prepare(source,out):
    if digest(source)!=DIGEST: raise ValueError('wrong source')
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(51087); mapping={}
    with zipfile.ZipFile(source) as z:
        if z.testzip() is not None: raise ValueError('bad CRC')
        for g,n in GROUPS.items():
            seq=rng.permutation(n).tolist();mapping[g]=seq
            arrays={}
            for anon,i in enumerate(seq):
                s=f'DocDataset/stripes/{g}'
                im=np.array(Image.open(io.BytesIO(z.read(f'{s}/{i}.png'))).convert('RGB'))
                mask=np.load(io.BytesIO(z.read(f'{s}/bg_mask/{i}.npy')),allow_pickle=False)
                if mask.shape!=im.shape[:2] or set(np.unique(mask))!={0,255}: raise ValueError('bad mask')
                arrays[f'i{anon}']=im;arrays[f'm{anon}']=mask>0
            np.savez_compressed(out/f'{g}.npz',**arrays)
    save(out/'mapping.json',mapping)

def cues(im,m):
    h,w=m.shape; y=np.arange(100,h-100);y=y[:len(y)//4*4]
    l=m.argmax(axis=1);r=w-1-m[:,::-1].argmax(axis=1)
    profiles_,paper=[],[]
    gray=im.mean(axis=-1)
    for edge,d in [(l,1),(r,-1)]:
        x=edge[y,None]+d*np.arange(2,9)
        valid=(x>=0)&(x<w)&m[y[:,None],np.clip(x,0,w-1)]
        x=x.clip(0,w-1); rgb=im[y[:,None],x]
        if valid.mean()<.5:raise ValueError('insufficient edge pixels')
        white=np.percentile(rgb[valid],85,axis=0)
        paper.append(white/255)
        dark=np.maximum(0,(white.mean()-gray[y[:,None],x])/max(white.mean(),1))*valid
        v=dark.sum(1)/np.maximum(valid.sum(1),1)
        v=v.reshape(-1,4).mean(1)
        profiles_.append(uniform_filter1d(v,3))
    return np.array(profiles_),np.array(paper)

def stroke_matrix(x):
    # Cosine, fixed full norm; linear correlation, no wrap.
    x=x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
    n=fft.next_fast_len(x.shape[-1]+40)
    f=fft.rfft(x,n=n,axis=-1)
    cc=fft.irfft(f[:,1,None,:]*f[None,:,0,:].conj(),n=n,axis=-1)
    return np.clip(np.maximum(cc[...,:41].max(-1),cc[...,-40:].max(-1)),0,1)

def fractional(m):
    n=len(m);v=np.zeros_like(m,dtype=float)
    for i in range(n):
        ok=np.arange(n)!=i
        v[i,ok]=(rankdata(m[i,ok],method='average')-1)/max(1,n-2)
    return v

def matrices(images,masks):
    base=scores([profiles(m,np.array(Image.fromarray(im).convert('L'))) for im,m in zip(images,masks)])
    v,p=zip(*(cues(im,m) for im,m in zip(images,masks)))
    base['stroke']=stroke_matrix(np.array(v));p=np.array(p)
    base['paper']=-np.abs(p[:,1,None,:]-p[None,:,0,:]).mean(-1)
    a,b,c=(fractional(base[k]) for k in ('shape','stroke','paper'))
    base['fusion']=.5*a+.5*b;base['fusion_paper']=.45*a+.45*b+.1*c
    return base

def predict(inp,out):
    result={}
    for g,n in GROUPS.items():
        with np.load(Path(inp)/f'{g}.npz',allow_pickle=False) as z:
            ims=[z[f'i{i}'] for i in range(n)];m=[z[f'm{i}'] for i in range(n)]
        mat=matrices(ims,m)
        result[g]={k:{'matrix':v.tolist(),'chain':chain(v)} for k,v in mat.items()}
    save(out,result)

def metrics(matrix,predchain,order):
    n=len(order);mat=np.array(matrix);ranks=[]
    for a,b in zip(order,order[1:]):
        v=mat[a,b];others=mat[a,np.arange(n)!=a]
        ranks.append(float(1+(others>v).sum()+.5*((others==v).sum()-1)))
    positives=set(zip(order,order[1:]))
    correct=len(positives.intersection(zip(predchain,predchain[1:])))
    return {'n':n-1,'top1':sum(r<=1 for r in ranks),'top3':sum(r<=3 for r in ranks),'top12':sum(r<=12 for r in ranks),'mrr':float(np.mean(1/np.array(ranks))),'chain_correct':correct,'exact':correct==n-1,'ranks':ranks}

def assess(source,mapping,pred,path):
    if digest(source)!=DIGEST:raise ValueError('wrong source')
    p=json.loads(Path(pred).read_text());m=json.loads(Path(mapping).read_text());out={}
    with zipfile.ZipFile(source) as z:
        for g,n in GROUPS.items():
            order=list(map(int,z.read(f'DocDataset/stripes/{g}/order.txt').split()))
            if sorted(order)!=list(range(n)) or sorted(m[g])!=list(range(n)):raise ValueError('bad order')
            order=[m[g].index(i) for i in order]
            out[g]={k:metrics(p[g][k]['matrix'],p[g][k]['chain'],order) for k in METHODS}
    summary={}
    for k in METHODS:
        r=[out[g][k] for g in GROUPS];n=sum(x['n'] for x in r)
        summary[k]={q:sum(x[q] for x in r) for q in ('n','top1','top3','top12','chain_correct','exact')}
        summary[k]['mrr']=sum(x['mrr']*x['n'] for x in r)/n
    save(path,{'groups':out,'summary':summary,'wrong_directed':sum(n*(n-1)-(n-1) for n in GROUPS.values())})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','predict','assess']);p.add_argument('args',nargs='+');a=p.parse_args()
    {'prepare':prepare,'predict':predict,'assess':assess}[a.stage](*a.args)
