"""Balanced graph partitions before layout, with matched joint layout search."""
import argparse,json,subprocess,random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.linalg import eigh
from feedback_s10e import read,matrices,render
from global_s10h import record
from retention_s10k import canonical,feature_matrix,boundary,geometry,ocr_score
from diversity_s10l import lexical_matrix,line_profiles,context,cohesion,retain_new
from local_s10f import tile_images
from chain_s10h import cautious

def graph(ids,pred,hyp,ocr):
    n=len(ids);ix={x:i for i,x in enumerate(ids)}
    rk={(r['from_id'],r['direction'],r['to_id']):int(r['rank']) for r in pred}
    a=np.zeros((n,n))
    for (x,d,y),v in rk.items():
        w=rk.get((y,{'RIGHT':'LEFT','LEFT':'RIGHT','DOWN':'UP','UP':'DOWN'}[d],x),13)
        if max(v,w)<=3:
            i,j=ix[x],ix[y];a[i,j]=a[j,i]=max(a[i,j],2/(v+w))
    cc=cautious(ids,pred,hyp);b=a.copy()
    for c in cc:
        for i,x in enumerate(c):
            for j,y in enumerate(c):
                if i<j:b[ix[x],ix[y]]+=1.2/(j-i);b[ix[y],ix[x]]+=1.2/(j-i)
    lex=lexical_matrix(ocr,ids);np.fill_diagonal(lex,0)
    return [a,b,b+.35*lex],cc

def canon_part(x):
    return 1-x if int(x[0]) else x.copy()

def cut(x,W):
    return float(W[np.ix_(x==0,x==1)].sum())

def distance(x,y):
    d=np.count_nonzero(x!=y);return min(d,len(x)-d)

def optimize(W,seed,steps=2500):
    n=len(W);rng=np.random.default_rng(seed);solutions=[]
    L=np.diag(W.sum(1))-W
    v=eigh(L,subset_by_index=[1,1])[1][:,0];spec=np.zeros(n,dtype=int);spec[np.argsort(v)[n//2:]]=1
    for start in range(8):
        x=spec.copy() if start==0 else rng.permutation(np.r_[np.zeros(n//2,int),np.ones(n//2,int)])
        s=2*x-1;h=W@s;now=cut(x,W);best=now;bx=x.copy()
        for k in range(steps):
            i=int(rng.integers(n));opp=np.flatnonzero(x!=x[i]);j=int(opp[rng.integers(len(opp))])
            # cut difference on flipping opposite labels, edge i-j remains crossing
            delta=s[i]*h[i]+s[j]*h[j]+2*W[i,j]
            t=.6*np.exp(-4*k/steps)
            if delta<=0 or rng.random()<np.exp(-delta/t):
                h-=2*s[i]*W[:,i]+2*s[j]*W[:,j];s[i]*=-1;s[j]*=-1;x[i]^=1;x[j]^=1;now+=delta
                if now<best-1e-8:best=now;bx=x.copy()
        solutions.append((cut(bx,W),canon_part(bx)))
    return sorted(solutions,key=lambda t:(t[0],tuple(t[1])))

def select_partitions(graphs):
    chosen=[];meta=[]
    for i,W in enumerate(graphs):
        solutions=optimize(W,61299+i)
        # Preserve different plausible partitions; no truth used.
        z=next((x for _,x in solutions if all(distance(x,y)>=4 for y in chosen)),None)
        if z is None:z=next((x for _,x in solutions if all(distance(x,y)>0 for y in chosen)),None)
        if z is None:z=solutions[0][1].copy() # multiply distinct starts even if identical partition
        chosen.append(z);meta.append(dict(graph=i,cut=cut(z,W),best_cut=solutions[0][0],starts=[float(v) for v,_ in solutions]))
    return chosen,meta

def layout_search(H,V,parts,exe,prefix,fixed,steps=80000):
    n=len(H)-1;inp=prefix.with_suffix('.in');states=prefix.with_suffix('.states')
    with inp.open('w') as f:
        f.write(f'{n} {steps} 61310 {int(fixed)} {len(parts)}\n')
        for m in [H,V]:np.savetxt(f,m,fmt='%.8f')
        for a in parts:f.write(' '.join(map(str,a))+'\n')
    subprocess.run([str(Path(exe).resolve()),str(inp),str(states)],check=True)
    out=[]
    for line in states.read_text().splitlines():
        k,part,valid,obj,*flat=line.split();b=np.array(flat,int).reshape(2,6,6)
        assert sorted(x for x in b.flat if x!=n)==list(range(n));assert all((q!=n).sum()==n//2 for q in b)
        if fixed:
            a=np.array([i for i in b[0].flat if i!=n]);z=parts[int(part)][a]
            assert np.all(z==z[0])
        out.append((b,int(part),int(valid)))
    return out

def run(inventory,pred,ocr,hyp,out,private,exe):
    g='C';out=Path(out);out.mkdir(exist_ok=False,parents=True);p=Path(private);p.mkdir(exist_ok=True,parents=True)
    inv=[r for r in read(inventory) if r['group']==g];ids=[r['id'] for r in inv];n=len(ids)
    oc={r['id']:r for r in read(ocr)};ori={i:int(oc[i]['ori']) for i in ids}
    pp=[r for r in read(pred) if r['group']==g];hh=[r for r in read(hyp) if r['group']==g];H,V=matrices(ids,pp)
    graphs,chains=graph(ids,pp,hh,oc);parts,pm=select_partitions(graphs)
    tiles=tile_images(inv,ori,Path(inventory).parent);F=feature_matrix(tiles,n);P=line_profiles(tiles,n);S=lexical_matrix(oc,ids)
    full=[];ret=[];mapping={};meta={'partitions':pm,'chains':chains}
    for k,z in enumerate(parts):
        b=np.array([np.r_[np.flatnonzero(z==i),np.full(4,n)].reshape(6,6) for i in [0,1]])
        full.append(record(g,90,k+1,b,ids,H,V)) # partition-only: only sheet count meaningful!
    cache={}
    for arm,fixed,rawarm,toparm in [('joint',False,91,93),('split',True,92,94)]:
        raw=layout_search(H,V,parts,exe,p/arm,fixed);unique={}
        for b,part,valid in raw:unique.setdefault(tuple(b.flat),(b,part,valid))
        boards=[x[0] for x in unique.values()];src=[x[1] for x in unique.values()]
        full.extend(dict(record(g,rawarm,k+1,b,ids,H,V),partition=src[k]) for k,b in enumerate(boards))
        miss=[i for i,b in enumerate(boards) if tuple(b.flat) not in cache]
        with ThreadPoolExecutor(max_workers=6) as ex:ocrnew=dict(zip(miss,ex.map(lambda i:ocr_score(boards[i],tiles),miss)))
        sc=[]
        for i,b in enumerate(boards):
            key=tuple(b.flat)
            if i in ocrnew:cache[key]=ocrnew[i]
            sc.append(dict(partition=src[i],geometry=geometry(b,H,V),boundary=boundary(b,F),context=context(b,P,n),lexical=cohesion(b,S,n),**cache[key]))
        ii=retain_new(sc,boards,n);labels=list('UVW');random.Random(61311+toparm).shuffle(labels);mapping[arm]={};sub=out/arm;sub.mkdir()
        for k,(i,lab) in enumerate(zip(ii,labels)):
            b=boards[i];l=dict(record(g,toparm,k+1,b,ids,H,V),partition=src[i]);ret.append(l);mapping[arm][lab]=l;render(b,ids,inv,ori,Path(inventory).parent,sub/f'C_{lab}')
        meta[arm]=dict(starts=12,steps_per_start=80000,valid_proposals=sum(v for _,_,v in raw),unique=len(boards),new_ocr=len(miss),scores=sc)
    for name,obj in [('full',full),('retained',ret),('map',mapping),('scores',meta)]:
        (p/f'{name}.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','hyp','out','private','exe']:a.add_argument(k)
    run(**vars(a.parse_args()))
