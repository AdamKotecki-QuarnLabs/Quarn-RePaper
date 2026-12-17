"""Diagnostic variants after seeing colour results. No target access."""
from color_s09e import profile,match
from context_s09e import images,rows,OUT,apply,write,permute
from null_s09e import pack
from guard_s09e import guard
import numpy as np
from pathlib import Path
import inspect,sys,types
import color_s09e

def variants():
    # Keep versioned behaviour of the frozen implementation; identity is tested.
    src=inspect.getsource(profile)+inspect.getsource(match)
    for name,old,new in [('identity','123.','123.'),('pitch121','123.','121.'),
            ('no_rule','1.2*rule','0.*rule'),('mask','(m>0)&((g>=85)|(r<135))','(m>0)')]:
        assert old in src
        ns=vars(color_s09e).copy()
        exec(src.replace(old,new),ns)
        yield name,ns['match']

def main(folder,work):
    with np.load(work/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    old=rows(x,t,y);imgs=images(folder)
    for name,fn in variants():
        mat=fn(imgs)
        file=work/'identity.csv' if name=='identity' else OUT/(name+'.csv')
        write(file,guard(old,rows(x,t,mat)))
        if name=='identity':
            assert file.read_bytes()==(OUT/'color.csv').read_bytes()
            fresh=mat
    np.save(work/'colour.npy',fresh)
    rng=np.random.default_rng(20261217)
    seq=[]
    for i in range(101):
        p=permute(h,rng) if i else np.arange(len(h));ix=np.ix_(p,p)
        m,ev=apply(x[ix],t[ix],fresh,d,h,trace=not i)
        opts=guard(old,rows(x,t,m))
        if not i:
            write(work/'repeat.csv',opts)
            assert (work/'repeat.csv').read_bytes()==(OUT/'combined.csv').read_bytes()
            evidence=[]
            for r in opts:
                if r['side'] not in 'BT':continue
                a=(r['src']-1)*2+int(r['side']=='T')
                b=(r['dst']-1)*2+((a%2)^1^r['turn'])
                for u,v in [(a,b),(b,a)]:
                    for side in (-1,1):
                        if (u,v,side) in ev:
                            k,l,val,err,c1,c2=ev[u,v,side]
                            evidence.append(dict(a=u,b=v,side=side,c=k,d=l,value=val,error=err,ac=c1,bd=c2))
            write(OUT/'combined_evidence.csv',list({tuple(t.values()):t for t in evidence}.values()))
        else:seq.append(pack(opts,len(x)//2))
    np.savez_compressed(OUT/'combined_null.npz',lists=np.stack(seq))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
