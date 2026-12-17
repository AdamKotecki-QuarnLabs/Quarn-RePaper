"""Estimate ruling period from interior pixels. No solve labels, positions or joins."""
import numpy as np
from pathlib import Path
import sys,hashlib
from context_s09e import images,rows,OUT,apply,write
from color_s09e import match
from guard_s09e import guard
from null_s09e import pack

def spectra(imgs):
    periods=np.arange(80.,165.01,.25)
    waves=np.exp(2j*np.pi*np.arange(512)[None,:]/periods[:,None])
    v=np.zeros((len(imgs),512))
    for i,im in enumerate(imgs):
        b,g,r,m=im[:,20:77].astype(float).transpose(2,0,1)
        w=(np.clip((216-r)/100,0,1)*(g>118)*(m>0)).mean(1)
        w[:35]=0;w[-35:]=0
        v[i,:len(w)]=w
    return periods,np.abs(v@waves.T)

def choose(periods,s):
    return float(periods[np.argmax(s.sum(0))])

def run(folder,work):
    imgs=images(folder)
    periods,s=spectra(imgs[::2])
    subsets=[('all',s),('odd',s[::2]),('even',s[1::2])]
    rng=np.random.default_rng(20261218)
    for i in range(100):
        subsets.append(('half'+str(i),s[rng.choice(len(s),len(s)//2,replace=False)]))
    choices=[dict(sample=name,n=len(part),pitch=choose(periods,part)) for name,part in subsets]
    write(OUT/'periods.csv',choices)
    with np.load(work/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    old=rows(x,t,y)
    fresh=match(imgs,choices[0]['pitch'])
    ctx,_=apply(x,t,fresh,d,h)
    out=guard(old,rows(x,t,ctx))
    write(OUT/'auto.csv',out)
    print(choices[:3],np.unique([r['pitch'] for r in choices[3:]],return_counts=True))
    print('automatic vs combined', (OUT/'auto.csv').read_bytes()==(OUT/'combined.csv').read_bytes())
    # Relabel and reverse at matrix level, then map predictions back.
    p=(2*rng.permutation(len(h)//2)[:,None]+(np.arange(2)^rng.integers(2,size=(len(h)//2,1)))).ravel()
    ix=np.ix_(p,p)
    xp,tp=x[ix],t[ix]
    m,_=apply(xp,tp,fresh[ix],d[p],h[p])
    moved=guard(rows(xp,tp,y[ix]),rows(xp,tp,m))
    def canonical(opts,perm):
        result=set()
        for r in opts:
            a,b=r['src']-1,r['dst']-1
            family='RL' if r['side'] in 'RL' else 'BT'
            k=perm[2*a+family.index(r['side'])]
            result.add((k//2,perm[2*b]//2,family[k%2],r['turn']^int(perm[2*a]%2)^int(perm[2*b]%2),r['rank'],r['side_rank']))
        return result
    expected=canonical(out,np.arange(len(h)))
    output=canonical(moved,p)
    print(len(expected),len(output),len(expected-output))
    assert output==expected

if __name__=='__main__':run(*map(Path,sys.argv[1:]))
