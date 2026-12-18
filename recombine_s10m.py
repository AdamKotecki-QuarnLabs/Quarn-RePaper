"""Crossover of whole-layout hypotheses via reversible cycles and partial donor blocks."""
import argparse,itertools,json,random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from component_s10j import aligned,cycles,apply,balanced
from local_s10f import group_inputs,tile_images,edge_set
from global_s10h import load_board,record
from retention_s10k import canonical,feature_matrix,boundary,geometry,rank01,ocr_score
from diversity_s10l import lexical_matrix,line_profiles,context,cohesion,distances,retain_new
from feedback_s10e import read,render

def transplant(p,q,slots,n):
    """Place donor slots by swaps; use blanks as fungible tokens; never duplicate a fragment."""
    z=p.copy();f=z.reshape(-1);t=q.reshape(-1);fixed=set()
    for i in sorted(slots):
        if f[i]!=t[i]:
            j=next(j for j in np.flatnonzero(f==t[i]) if j not in fixed)
            f[i],f[j]=f[j],f[i]
        fixed.add(i)
    assert np.array_equal(f[list(slots)],t[list(slots)])
    return z

def crossover(p,q,n,H,V,width=64):
    """Yield partial mixtures; exact cycle subsets <=8, otherwise width-limited beam."""
    qq=aligned(p,q);cc=cycles(p,qq,n);out=[]
    if len(cc)<=8:
        ss=[s for k in range(1,len(cc)) for s in itertools.combinations(range(len(cc)),k)]
    else:
        beam=[()]
        for i in range(len(cc)):
            beam=sorted(set(beam+[s+(i,) for s in beam]),key=lambda s:(-geometry(apply(p,qq,cc,s),H,V),s))[:width]
        ss=[s for s in beam if 0<len(s)<len(cc)]
    for s in ss:
        z=apply(p,qq,cc,s)
        if balanced(p,z,n):out.append((z,'cycle'))
    # Row, neighbouring row-pair, column, and quadrant transplants on each page.
    for k in range(len(p)):
        grid=np.arange(k*36,(k+1)*36).reshape(6,6)
        blocks=[r for r in grid]+[grid[i:i+2].ravel() for i in range(5)]+[grid[:,i] for i in range(6)]+[grid[i:i+3,j:j+3].ravel() for i in [0,3] for j in [0,3]]
        for slots in blocks:
            z=transplant(p,qq,slots,n)
            if balanced(p,z,n):out.append((z,'block'))
    return out

def make_pool(parent,base,n,H,V):
    seeds=[parent]+base;unique={};origin={}
    def add(b,tag):
        z=canonical(b);k=tuple(z.flat)
        if k not in unique:unique[k]=z;origin[k]=tag
    for z in seeds:add(z,'seed')
    for i,j in itertools.permutations(range(len(seeds)),2):
        for z,tag in crossover(seeds[i],seeds[j],n,H,V):add(z,tag)
    return list(unique.values()),list(origin.values())

def shortlist_new(boards,origin,parent,base,gs,bs,cs,ls,lost,n,limit=12):
    quality=.40*rank01(gs)+.20*rank01(bs)+.25*rank01(cs)+.15*rank01(ls)
    picks=[]
    for z in [parent]+base:
        i=next(i for i,b in enumerate(boards) if np.array_equal(canonical(z),b))
        if i not in picks:picks.append(i)
    # Reserve one slot for lock-safe challenger (if available) and one for raw geometry.
    for eligible,v in [(np.array(lost)==0,quality),(np.ones(len(boards),bool),gs)]:
        i=next((int(i) for i in np.argsort(-v,kind='stable') if eligible[i] and i not in picks),None)
        if i is not None:picks.append(i)
    while len(picks)<min(limit,len(boards)):
        cand=[]
        for i,b in enumerate(boards):
            if i in picks:continue
            ds=[distances(b,boards[k],n) for k in picks]
            d=min(.6*x+.4*y for x,y in ds)
            cand.append((.7*quality[i]+.3*d-.10*min(lost[i],5)/5,-i,i))
        picks.append(max(cand)[2])
    return picks

def run(inventory,pred,ocr,initial,previous,out,private):
    g='C';out=Path(out);out.mkdir(exist_ok=False,parents=True);p=Path(private);p.mkdir(exist_ok=True,parents=True)
    prev=Path(previous);data=json.loads((prev/'retained.json').read_text())
    inv,ids,ori,H,V,parent,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
    base=[load_board(l,ids) for l in sorted([l for l in data if l['arm']==64],key=lambda x:x['rank'])]
    tiles=tile_images(inv,ori,Path(inventory).parent);F=feature_matrix(tiles,n);P=line_profiles(tiles,n)
    S=lexical_matrix({r['id']:r for r in read(ocr)},ids)
    locks=edge_set(parent,n)&acc
    boards,origin=make_pool(parent,base,n,H,V)
    gs=np.array([geometry(b,H,V) for b in boards]);bs=np.array([boundary(b,F) for b in boards]);cs=np.array([context(b,P,n) for b in boards]);ls=np.array([cohesion(b,S,n) for b in boards]);lost=np.array([len(locks-edge_set(b,n)) for b in boards])
    picks=shortlist_new(boards,origin,parent,base,gs,bs,cs,ls,lost,n)
    # Cache results solely from control's 12 already scored candidates.
    prevscore=json.loads((prev/'scores.json').read_text())['diverse'];old=[l for l in data if l['arm']==62]
    cached={tuple(canonical(load_board(l,ids)).flat):s for l,s in zip(sorted(old,key=lambda x:x['rank']),prevscore)}
    missing=[i for i in picks if tuple(boards[i].flat) not in cached]
    with ThreadPoolExecutor(max_workers=6) as ex:ocrnew=dict(zip(missing,ex.map(lambda i:ocr_score(boards[i],tiles),missing)))
    sc=[]
    for i in picks:
        s=ocrnew[i] if i in ocrnew else cached[tuple(boards[i].flat)]
        sc.append(dict(pool_index=i+1,origin=origin[i],geometry=float(gs[i]),boundary=float(bs[i]),context=float(cs[i]),lexical=float(ls[i]),lost_locks=int(lost[i]),**{k:s[k] for k in ['ocr','characters','words','lines']}))
    short=[boards[i] for i in picks]
    # Identical final rank rule to S10l; the control has 12 candidates, same top3 budget.
    ii=retain_new(sc,short,n)
    full=[dict(record(g,70,i+1,b,ids,H,V),origin=origin[i],lost_locks=int(lost[i])) for i,b in enumerate(boards)]
    ret=[record(g,71,k+1,b,ids,H,V) for k,b in enumerate(short)]
    mp={};labels=list('UVW');random.Random(61289).shuffle(labels)
    for k,(i,lab) in enumerate(zip(ii,labels)):
        z=short[i];l=dict(record(g,72,k+1,z,ids,H,V),pool_index=picks[i]+1,origin=origin[picks[i]],lost_locks=int(lost[picks[i]]))
        mp[lab]=l;ret.append(l);render(z,ids,inv,ori,Path(inventory).parent,out/f'C_{lab}')
    for name,obj in [('full',full),('retained',ret),('map',mp),('scores',dict(pool_count=len(boards),locks=len(locks),actual_new_ocr=len(missing),shortlist=sc))]:
        (p/f'{name}.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','initial','previous','out','private']:a.add_argument(k)
    run(**vars(a.parse_args()))
