"""Matched local perturbation of a top-three beam; external blind judge selects labels."""
import argparse,itertools,json,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from feedback_s10e import read,render,valid,objective,canonical
from bands_s10t import band_score

def score(b,z):
    F=z['F'];return float(objective(b,z['H'],z['V'])+12*z['R'][b[0],b[1]].sum()+F[b[:,:,0],0].sum()+F[b[:,:,5],1].sum()+F[b[:,0,:],2].sum()+F[b[:,5,:],3].sum()+1.5*band_score(b,z['P']))

def proposals(b,n=64):
    a=b.reshape(-1)
    for i,j in itertools.combinations(range(72),2):
        c=a.copy()
        if a[i]!=a[j] and (i//36==j//36 or (a[i]!=n and a[j]!=n)):
            c[i],c[j]=c[j],c[i];yield 'swap',c.reshape(2,6,6)
        else:yield 'swap',None
    # Fixed 180 structural proposals: rows or columns, shifts or pair exchanges.
    for p,axis in itertools.product(range(2),range(2)):
        for i in range(6):
            for shift in (-2,-1,1,2,3):
                c=b.copy();v=c[p] if axis==0 else c[p].T;v[i]=np.roll(v[i],shift);yield 'strip',c
        for i,j in itertools.combinations(range(6),2):
            c=b.copy();v=c[p] if axis==0 else c[p].T;v[[i,j]]=v[[j,i]];yield 'strip',c

def expand(parents,z):
    rows=[];count=0
    for p,b in enumerate(parents):
        rows.append((p,'parent',b,score(b,z)))
        best={}
        for kind,c in proposals(b):
            count+=1
            if c is None or np.array_equal(c,b):continue
            s=score(c,z)
            if kind not in best or s>best[kind][0]:best[kind]=(s,c)
        for k,(s,c) in best.items():rows.append((p,k,c,s))
    return rows,count

def decode(r,ids):
    ix={s:i for i,s in enumerate(ids)}
    return np.array([[[len(ids) if v is None else ix[v] for v in row] for row in b] for b in r['boards']])

def entry(b,ids,score,arm,rank):
    return dict(group='C',arm=arm,rank=rank,objective=score,boards=[[[None if i==len(ids) else ids[i] for i in row] for row in p]for p in b])

def select(rows):
    out=[]
    for p,k,b,s in sorted(rows,key=lambda x:-x[3]):
        if not any(np.array_equal(canonical(b),canonical(x[2])) for x in out):out.append((p,k,b,s))
        if len(out)==3:break
    return out

def stage(work,out,seed,parentsfile=None):
    w=Path(work);o=Path(out);o.mkdir(parents=True,exist_ok=False)
    z=dict(np.load(w/'prediction/evidence.npz'));ids=z['ids'].tolist()
    src=json.loads(Path(parentsfile or w/'prediction/layouts.json').read_text())
    parents=[decode(r,ids) for r in src if parentsfile or r['arm']==122]
    assert len(parents)==3
    rows,count=expand(parents,z)
    inv=[r for r in read(w/'blind/inventory.csv') if r['group']=='C'];ori={r['id']:int(r['ori']) for r in read(w/'ocr_orientation.csv')}
    panel=o/'blind';panel.mkdir()
    order=list(range(len(rows)));random.Random(seed).shuffle(order)
    mapping={}
    for label,i in zip('JKLMNPQRS',order):
        p,k,b,s=rows[i];valid(b,len(ids));mapping[label]=dict(**entry(b,ids,s,0,i+1),parent=p,kind=k)
        render(b,ids,inv,ori,w/'blind',panel/label)
    (o/'mapping.json').write_text(json.dumps(mapping,indent=2))
    (o/'control.json').write_text(json.dumps([entry(b,ids,s,131,i+1) for i,(_,_,b,s) in enumerate(select(rows))],indent=2))
    (o/'budget.json').write_text(json.dumps(dict(proposals=count,parents=3,pool=len(rows))))
def choose(stage,choices,out):
    d=json.loads((Path(stage)/'mapping.json').read_text());q=json.loads(Path(choices).read_text());ls=q['ranking']
    if len(ls)!=3 or len(set(ls))!=3 or not set(ls)<=set(d):raise ValueError('invalid ranking')
    a=[dict(d[l],arm=132,rank=i+1,label=l) for i,l in enumerate(ls)]
    # Page interchange does not create an independent hypothesis.
    if len({min(str(r['boards']),str(r['boards'][::-1])) for r in a})!=3:raise ValueError('duplicate layouts')
    Path(out).write_text(json.dumps(a,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    s=sub.add_parser('stage');s.add_argument('work');s.add_argument('out');s.add_argument('--seed',type=int,required=True);s.add_argument('--parentsfile')
    s=sub.add_parser('choose');s.add_argument('stage');s.add_argument('choices');s.add_argument('out')
    q=vars(a.parse_args());cmd=q.pop('cmd');globals()[cmd](**q)
