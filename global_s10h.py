"""Global row/column permutations and two-round top3 semantic/control beam."""
import argparse,itertools,json,random
from pathlib import Path
import numpy as np
from local_s10f import group_inputs,edge_set
from local_s10g import exact,permutations
from feedback_s10e import objective,render
ORD=np.array(list(itertools.permutations(range(6))))
def axis_rank(b,H,V,locks=(),keep=12):
    """For one page, the row and column orders have separable pair objectives."""
    a=b[0];rmat=V[a[:,None,:],a[None,:,:]].sum(axis=2)
    cmat=H[a.T[:,None,:],a.T[None,:,:]].sum(axis=2)
    def rank(mat,axis,dir):
        score=mat[ORD[:,:-1],ORD[:,1:]].sum(axis=1)
        if locks:
            pos={int(x):(y,z) for y,row in enumerate(a) for z,x in enumerate(row)}
            for u,d,v in locks:
                if d==dir:
                    x,y=pos[u][axis],pos[v][axis]
                    valid=((ORD[:,:-1]==x)&(ORD[:,1:]==y)).any(axis=1)
                    score=np.where(valid,score,-np.inf)
        return [(float(score[i]),ORD[i]) for i in np.argsort(-score,kind='stable')[:keep] if np.isfinite(score[i])]
    rr=rank(rmat,0,'DOWN');cc=rank(cmat,1,'RIGHT')
    results=[]
    for rs,r in rr:
        for cs,c in cc:
            z=a[np.ix_(r,c)][None,:,:];results.append((rs+cs,z))
    return [z for s,z in sorted(results,key=lambda x:(-x[0],tuple(x[1].flat)))]
def uniq(boards,H,V,keep=5,diverse=False):
    arr=sorted({tuple(b.flat):b for b in boards}.values(),key=lambda z:(-objective(z,H,V),tuple(z.flat)))
    if not diverse:return arr[:keep]
    out=[]
    for b in arr:
        if all(np.count_nonzero(b!=x)>=6 for x in out):out.append(b)
        if len(out)==keep:break
    for b in arr:
        if len(out)==keep:break
        if not any(np.array_equal(b,x) for x in out):out.append(b)
    return out
def build_pool(parents,H,V,locks,roundno):
    out=[]
    for p in parents:
        out.append(p)
        out+=axis_rank(p,H,V,(),keep=6)[:8]
        if locks<=edge_set(p,len(H)-1):
            out+=axis_rank(p,H,V,locks,keep=6)[:8]
        if roundno==2:
            for z in [exact([permutations(row) for row in p[0]],H,V),
                      exact([permutations(row) for row in p[0].T],V,H).transpose(0,2,1)]:
                out.append(z);out+=axis_rank(z,H,V,(),keep=6)[:8]
    # Preserve nominated first parent as one of the five visible hypotheses.
    primary=parents[0];others=[z for z in uniq(out,H,V,keep=12,diverse=True) if not np.array_equal(z,primary)]
    return [primary]+others[:4]
def load_board(l,ids):
    ix={i:k for k,i in enumerate(ids)};n=len(ids)
    return np.array([[[n if i is None else ix[i] for i in row] for row in p]for p in l['boards']])
def record(g,arm,rank,b,ids,H,V):
    n=len(ids);return dict(group=g,arm=arm,rank=rank,objective=objective(b,H,V),boards=[[[None if i==n else ids[i] for i in r]for r in p]for p in b])
def stage(inventory,pred,ocr,initial,out,mapfile,roundno,prevmap=None,choices=None):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);m={};control=[]
    initial_data=json.loads(Path(initial).read_text())
    pm=json.loads(Path(prevmap).read_text()) if prevmap else {};ch=json.loads(Path(choices).read_text()) if choices else {}
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,initial,g)
        locks=edge_set(b,len(ids))&acc
        if roundno==1:
            parents=[load_board(l,ids) for l in initial_data if l['group']==g and l['arm']==3]
            sem=geom=build_pool(parents,H,V,locks,1)
        else:
            d=pm[g];base=[load_board(d[k],ids) for k in d]
            order=ch[g]['ranking'];assert len(order)==3 and len(set(order))==3 and set(order)<=set(d)
            semparents=[load_board(d[k],ids) for k in order]
            geomparents=uniq(base,H,V,3)
            sem=build_pool(semparents,H,V,locks,2);geom=build_pool(geomparents,H,V,locks,2)
        m[g]={}
        order=list(range(len(sem)));random.Random(61239+roundno*10+ord(g)).shuffle(order)
        for label,k in zip('UVWXY',order):
            z=sem[k];m[g][label]=record(g,20+roundno,k+1,z,ids,H,V)
            render(z,ids,inv,ori,Path(inventory).parent,out/f'{g}_{label}')
        control.extend(record(g,22+roundno,k+1,z,ids,H,V) for k,z in enumerate(uniq(geom,H,V,3)))
    Path(mapfile).write_text(json.dumps(m,indent=2));Path(mapfile+'.control.json').write_text(json.dumps(control,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['inventory','pred','ocr','initial','out','mapfile']:p.add_argument(arg)
    p.add_argument('--roundno',type=int,required=True);p.add_argument('--prevmap');p.add_argument('--choices')
    stage(**vars(p.parse_args()))
