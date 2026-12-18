"""Bounded matched-budget crossover from elite versus archive, with separate top3 ablation."""
import argparse,json,itertools,random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.optimize import linear_sum_assignment
from local_s10f import group_inputs,tile_images,edge_set
from global_s10h import load_board,record
from retention_s10k import canonical,feature_matrix,boundary,geometry,rank01,ocr_score
from diversity_s10l import lexical_matrix,line_profiles,context,cohesion,distances,retain_new
from recombine_s10m import crossover,shortlist_new
from feedback_s10e import read,render

def distinct(boards):
    out={}
    for b in boards:
        z=canonical(b);out.setdefault(tuple(z.flat),z)
    return list(out.values())

def pair_schedule(seeds,n,wide,budget=12):
    if not wide:
        pairs=list(itertools.permutations(range(len(seeds)),2))
        return list(itertools.islice(itertools.cycle(pairs),budget))
    # One role as donor and recipient for each seed when the archive has 12.
    d=np.array([[.6*x+.4*y for x,y in [distances(a,b,n) for b in seeds]] for a in seeds])
    np.fill_diagonal(d,-1e6)
    i,j=linear_sum_assignment(-d)
    return list(zip(map(int,i),map(int,j)))[:budget]

def bounded_pool(seeds,n,H,V,wide,cap=40):
    unique={tuple(b.flat):(b,'seed') for b in seeds};detail=[]
    for k,(i,j) in enumerate(pair_schedule(seeds,n,wide)):
        raw=crossover(seeds[i],seeds[j],n,H,V)
        r=random.Random(61029+k)
        cyc=[b for b,t in raw if t=='cycle'];blk=[b for b,t in raw if t=='block'];r.shuffle(cyc);r.shuffle(blk)
        # 20 per operation, transfer unused budget to the other.
        a=min(len(cyc),cap//2);b=min(len(blk),cap-a);a=min(len(cyc),cap-b)
        picked=[(z,'cycle') for z in cyc[:a]]+[(z,'block') for z in blk[:b]]
        for z,t in picked:
            z=canonical(z);unique.setdefault(tuple(z.flat),(z,t))
        detail.append(dict(pair=[i,j],raw=len(raw),proposed=len(picked),cycles=a,blocks=b))
    return [v[0] for v in unique.values()],[v[1] for v in unique.values()],detail

def retain_roles(sc,boards,n):
    g=rank01([x['geometry'] for x in sc]);b=rank01([x['boundary'] for x in sc]);o=rank01([x['ocr'] for x in sc]);c=rank01([x['context'] for x in sc]);l=rank01([x['lexical'] for x in sc])
    picked=[int(np.argmax(g))]
    positional=.45*b+.30*c+.25*o
    picked.append(next(int(i) for i in np.argsort(-positional,kind='stable') if i not in picked))
    quality=.35*g+.45*l+.20*o
    scores=[]
    for i in range(len(sc)):
        if i not in picked:
            q=min(.35*x+.65*y for x,y in [distances(boards[i],boards[j],n) for j in picked])
            scores.append((.7*quality[i]+.3*q,-i,i))
    picked.append(max(scores)[2]);return picked

def run(inventory,pred,ocr,initial,previous,out,private):
    g='C';out=Path(out);out.mkdir(exist_ok=False,parents=True);p=Path(private);p.mkdir(exist_ok=True,parents=True)
    prev=Path(previous);data=json.loads((prev/'retained.json').read_text())
    inv,ids,ori,H,V,parent,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
    base=[load_board(l,ids) for l in sorted([l for l in data if l['arm']==64],key=lambda x:x['rank'])]
    archive=[load_board(l,ids) for l in sorted([l for l in data if l['arm']==62],key=lambda x:x['rank'])]
    elite=distinct([parent]+base);wide=distinct(archive);assert len(elite)>=3 and len(wide)==12
    tiles=tile_images(inv,ori,Path(inventory).parent);F=feature_matrix(tiles,n);P=line_profiles(tiles,n)
    S=lexical_matrix({r['id']:r for r in read(ocr)},ids);locks=edge_set(parent,n)&acc
    oldsc=json.loads((prev/'scores.json').read_text())['diverse']
    cache={tuple(canonical(b).flat):s for b,s in zip(archive,oldsc)}
    records=[];full=[];mapping={};meta={}
    for arm,seeds,broad,rawarm,shortarm,oldarm,newarm in [('elite',elite,False,80,82,84,86),('archive',wide,True,81,83,85,87)]:
        boards,origin,detail=bounded_pool(seeds,n,H,V,broad)
        gs=np.array([geometry(b,H,V) for b in boards]);bs=np.array([boundary(b,F) for b in boards]);cs=np.array([context(b,P,n) for b in boards]);ls=np.array([cohesion(b,S,n) for b in boards]);lost=np.array([len(locks-edge_set(b,n)) for b in boards])
        picks=shortlist_new(boards,origin,parent,base,gs,bs,cs,ls,lost,n)
        missing=[i for i in picks if tuple(boards[i].flat) not in cache]
        with ThreadPoolExecutor(max_workers=6) as ex:ocrnew=dict(zip(missing,ex.map(lambda i:ocr_score(boards[i],tiles),missing)))
        sc=[]
        for i in picks:
            key=tuple(boards[i].flat)
            if i in ocrnew:cache[key]=ocrnew[i]
            s=cache[key]
            sc.append(dict(pool_index=i+1,origin=origin[i],geometry=float(gs[i]),boundary=float(bs[i]),context=float(cs[i]),lexical=float(ls[i]),lost_locks=int(lost[i]),**{k:s[k] for k in ['ocr','characters','words','lines']}))
        short=[boards[i] for i in picks]
        old=retain_new(sc,short,n);new=retain_roles(sc,short,n)
        full.extend(dict(record(g,rawarm,i+1,b,ids,H,V),origin=origin[i],lost_locks=int(lost[i])) for i,b in enumerate(boards))
        records.extend(record(g,shortarm,k+1,b,ids,H,V) for k,b in enumerate(short))
        for mode,ii,number in [('old',old,oldarm),('roles',new,newarm)]:
            records.extend(dict(record(g,number,k+1,short[i],ids,H,V),pool_index=picks[i]+1,origin=origin[picks[i]],lost_locks=int(lost[picks[i]])) for k,i in enumerate(ii))
            # Compare elite old vs archive roles with two blind judges; other choices are automatic ablations.
            if (arm,mode) in [('elite','old'),('archive','roles')]:
                sub=out/arm;sub.mkdir();labels=list('UVW');random.Random(61290+number).shuffle(labels);mapping[arm]={}
                for k,(i,lab) in enumerate(zip(ii,labels)):
                    z=short[i];mapping[arm][lab]=dict(record(g,number,k+1,z,ids,H,V),pool_index=picks[i]+1,origin=origin[picks[i]])
                    render(z,ids,inv,ori,Path(inventory).parent,sub/f'C_{lab}')
        meta[arm]=dict(seed_count=len(seeds),pool_count=len(boards),pair_schedule=detail,proposed=sum(x['proposed'] for x in detail),actual_new_ocr=len(missing),shortlist=sc,old=old,roles=new,locks=len(locks))
    for name,obj in [('full',full),('retained',records),('map',mapping),('scores',meta)]:
        (p/f'{name}.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','initial','previous','out','private']:a.add_argument(k)
    run(**vars(a.parse_args()))
