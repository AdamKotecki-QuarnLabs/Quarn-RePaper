"""Average relative end scores before applying spatial context. No key access."""
from pathlib import Path
import numpy as np
from context_s09e import images,rows,apply,write
from pitch_s09e import choose,spectra
from color_s09e import match
from guard_s09e import guard
from null_s09e import pack
import hashlib,sys
OUT=Path(__file__).parent/'docs/S09f'
WEIGHTS=np.array([1,2,3,4,3,2,1],float)/16

def measure(imgs):
    periods,s=spectra(imgs[::2])
    rng=np.random.default_rng(20261218)
    return np.array([choose(periods,s)]+[choose(periods,s[rng.choice(len(s),len(s)//2,replace=False)]) for _ in range(100)])

def average(cache,p):
    return sum(weight*cache[p+(i-3)/4] for i,weight in enumerate(WEIGHTS))

def generate(x,t,y,d,h,fresh):
    ctx,_=apply(x,t,fresh,d,h)
    return guard(rows(x,t,y),rows(x,t,ctx))

def run(folder,work):
    src=work/'s09e'
    imgs=images(folder)
    assert len(imgs)==378
    with np.load(src/'matrix.npz') as data:
        args=[data[k] for k in ('x','lag','y','d','h')]
    samples=measure(imgs)
    cache={}
    for p in sorted({p+i/4 for p in samples for i in range(-3,4)}):
        cache[p]=match(imgs,p)
        np.save(work/'cache'/f'freq_{p:.2f}.npy',cache[p])
        print('score',p,flush=True)
    assert np.array_equal(cache[samples[0]],np.load(src/'colour.npy'))
    pitches=np.unique(samples)
    for mode in ('single','average'):
        lists=[]
        for p in pitches:
            z=cache[p] if mode=='single' else average(cache,p)
            pred=generate(*args,z)
            if p==samples[0]:write(OUT/(mode+'.csv'),pred)
            lists.append(pack(pred,189))
        np.savez_compressed(OUT/(mode+'.npz'),samples=samples,pitches=pitches,lists=lists)
    assert (OUT/'single.csv').read_bytes()==(OUT.parent/'S09e/auto.csv').read_bytes()
    with np.load(OUT.parent/'S09e/sensitivity.npz') as ref,np.load(OUT/'single.npz') as single:
        assert np.array_equal(ref['lists'],single['lists'])
    print('full and all seven sensitivity rankings reproduced')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
