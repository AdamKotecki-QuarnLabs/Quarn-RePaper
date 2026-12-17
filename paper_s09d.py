"""Soft compatibility on rectified DARPA paper. Inference has no access to reference positions."""
import numpy as np
from scipy import fft
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.stats import rankdata
from pathlib import Path
import sys,hashlib,csv
from ends_s08l2 import parts,describe
OUT=Path(__file__).parent/'docs/S09d'

def long_edge(im,right):
    m=im[:,:,3]>0
    red=im[:,:,2].astype(float);green=im[:,:,1].astype(float)
    yellow=m&((green>=70)|(red<145))
    left=yellow.argmax(1);last=96-yellow[:,::-1].argmax(1)
    valid=(last-left>46)&(np.arange(len(m))>=18)&(np.arange(len(m))<len(m)-18)
    pos=last if right else left
    ix=(pos[:,None]+(-1 if right else 1)*np.arange(1,11)).clip(0,96)
    band=red[np.arange(len(m))[:,None],ix]
    black=np.clip((160-band)/118,0,1)
    black*=m[np.arange(len(m))[:,None],ix]
    line=np.clip((213-red[:,26:71])/85,0,1)*(green[:,26:71]>90)*m[:,26:71]
    line=smooth(line.mean(1),1.6)
    ink=smooth(black[:,:5].mean(1),1.85)
    inner=smooth(black[:,5:].mean(1),2.2)
    if valid.any():
        outline=np.interp(np.arange(len(m)),np.where(valid)[0],pos[valid])
        contour=smooth(outline,1.3)-smooth(outline,12)
    else:contour=np.zeros(len(m))
    signal=np.stack([ink,inner,line,contour])*valid
    # Correlation and normalization must use the same common interval.
    return np.pad(np.vstack([signal,signal**2,valid.astype(float)]),((0,0),(0,512-len(m)))).astype('f')

def lateral(images):
    n=len(images)
    L,R=[fft.rfft(np.stack([long_edge(im,right) for im in images]),n=1024) for right in [False,True]]
    lag=np.arange(-340,341)
    out=np.full((2,n,n),-np.inf,'f')
    shift=np.zeros(out.shape,'i2')
    for i in range(n):
        def conv(a,b):
            return fft.irfft(a*b.conj(),n=1024)[:,:,lag]
        xy=conv(R[i,:4],L[:,:4])
        aa=conv(R[i,4:8],L[:,8:9])
        bb=conv(R[i,8:9],L[:,4:8])
        ln=conv(R[i,8:9],L[:,8:9])[:,0]
        penalty=np.array([3.,3.,1.,18.])[None,:,None]
        norm=(aa+bb).clip(0)
        sim=(2*xy/(norm+penalty)).transpose(1,0,2)
        # A visible unpaired stroke counts against a join, blank/blank is neutral.
        compat=sim[:2]-.27*((norm[:,:2]-2*xy[:,:2])/(norm[:,:2]+4)).transpose(1,0,2)
        total=compat[0]+.28*compat[1]+.34*sim[2]+.16*sim[3]
        valid=(ln>=154.5)&(np.arange(n)[:,None]//2!=i//2)
        for k,r in enumerate((total,sim[3])):
            s=np.where(valid,r,-np.inf)
            out[k,i]=s.max(1);shift[k,i]=lag[s.argmax(1)]
    return out,shift

def tip(im):
    p,phase,q=describe(im)
    m=im[:,:,3]>0
    x=np.arange(19,78)
    v=len(im)-1-m[::-1,x].argmax(0)
    ix=(v[None,:]-np.arange(2,10)[:,None]).clip(0,len(im)-1)
    dark=np.clip((150-im[ix,x,2].astype(float))/120,0,1)*m[ix,x]
    return p,phase,q,smooth(dark.mean(0),2.)

def ends(images):
    a,e,q,b=map(np.stack,zip(*(tip(im) for im in images)))
    n=len(a)
    out=np.full((n,n),-np.inf,'f')
    for k in range(-5,6):
        sl=slice(5+k,54+k)
        u=a[:,None,5:54]+a[None,:,::-1][:,:,sl]
        mid=u.mean(-1)
        loss=np.minimum(np.abs(u-mid[:,:,None]),12.).mean(-1)
        x,y=b[:,None,5:54],b[None,:,::-1][:,:,sl]
        gap=((x-y)**2).sum(-1)
        mass=(x*x+y*y).sum(-1)
        ink=(mass-1.6*gap)/(mass+3)
        delta=np.abs((e[:,None]+e[None,:]+1+mid+60.5)%121-60.5)
        rules=np.where(np.minimum(q[:,None],q[None,:])>.35,np.exp(-delta/8.),.12)
        val=-loss/4.-.045*abs(k)+1.2*rules+1.15*ink
        np.maximum(out,val,out=out)
    return (out+out.T)/2

def relative(v):
    ok=np.isfinite(v)
    p=np.zeros_like(v)
    for i in range(len(v)):
        arr=v[i,ok[i]]
        if not len(arr):continue
        z=(arr-arr.mean())/max(.0001,float(arr.std()))
        p[i,ok[i]]=.42*z-np.log(rankdata(-arr))
    return p

def ranking(s):
    v=s.copy()
    v[np.arange(len(v))[:,None]//2==np.arange(len(v))[None,:]//2]=-np.inf
    return np.where(np.isfinite(v),.5*(relative(v)+relative(v.T).T),-np.inf)

def run(folder):
    pieces=list(parts(folder));rng=np.random.default_rng(611)
    assert len(pieces)==189
    seq=[pieces[k][1][::-1,::-1] if rng.integers(2) else pieces[k][1] for k in rng.permutation(len(pieces))]
    imgs=[v for im in seq for v in (im,im[::-1,::-1])]
    scores,lags=lateral(imgs);mat=ends(imgs)
    for t,name in enumerate(('soft','outline')):
        opts=[]
        for sides,score in [('RL',ranking(scores[t])),('BT',ranking(mat))]:
            for i,row in enumerate(score):
                seen=set()
                for j in np.argsort(-row,kind='stable'):
                    if not np.isfinite(row[j]):break
                    if j//2 in seen:continue
                    seen.add(j//2)
                    opts.append(dict(src=i//2+1,dst=int(j//2)+1,side=sides[i%2],turn=int(i%2^j%2^(sides=='BT')),
                           lag=int(lags[t,i,j]) if sides=='RL' else '',score=round(float(row[j]),6),side_rank=len(seen)))
                    if len(seen)==5:break
        seen={}
        for r in sorted(opts,key=lambda r:(r['side_rank'],-r['score'])):
            u=seen.setdefault(r['src'],set());r['rank']=0
            if len(u)<5 and r['dst'] not in u:
                u.add(r['dst']);r['rank']=len(u)
        path=OUT/(name+'.csv')
        with path.open('w') as f:
            w=csv.DictWriter(f,fieldnames=opts[0],lineterminator='\n');w.writeheader();w.writerows(opts)
        print(name,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':run(Path(sys.argv[1]))
