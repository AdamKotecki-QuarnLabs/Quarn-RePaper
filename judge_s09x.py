"""Paired allocation experiment, common blinded start."""
import argparse,csv,json,random,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from propose_s09v import render,features,load
from basket_s09t import panel
SEED=9037
N=18
ARMS=['dynamic','strong','protected']
def generate(pack,out):
    out=Path(out);rng=random.Random(SEED);keys=[]
    missing_ids=rng.sample(range(1,10),4)+rng.sample(range(10,19),5);positions=[1]*3+[2]*3+[3]*3;rng.shuffle(positions);missing=dict(zip(missing_ids,positions))
    with zipfile.ZipFile(pack) as z:
        names=sorted(n for n in z.namelist() if '/my_dataset/' in n and n.endswith('.md'))[-2:]
        for j,name in enumerate(names):
            # Ignore document metadata, re-render body in three font families.
            txt=z.read(name).decode().splitlines();txt=' '.join(s for s in txt if s and not s.startswith(('#','**Date:')))
            arr,lines=render(txt,['LiberationSerif-Regular.ttf','LiberationSans-Regular.ttf'][j])
            H,W=96,148
            page=out/'pages'/f'{j+1:02d}.png';page.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(arr).save(page)
            bands=[];pool=[];anchors=[]
            for row in range(len(lines)-1):
                y=10+48*row;band=arr[y:y+H]; 
                if band.shape[0]!=H:continue
                for x in range(20,arr.shape[1]-W,12):
                    p=band[:,x:x+W]
                    if (p<140).mean()>=.035:pool.append((row,x,p.copy()))
                for x in range(20,arr.shape[1]-4*W,9):
                    p=band[:,x:x+4*W];parts=[p[:,k*W:(k+1)*W] for k in range(4)]
                    if min((q<140).mean() for q in parts)<.035:continue
                    kinds=['ink' if ((a[:,-1]<140)&(b[:,0]<140)).any() else 'gap' if not ((a[:,-1]<140)|(b[:,0]<140)).any() else 'edge' for a,b in zip(parts,parts[1:])]
                    if 'ink' in kinds:anchors.append((row,x,parts,kinds))
            rng.shuffle(anchors);used=set()
            for _ in range(9):
                row,x,parts,kinds=next(a for a in anchors if a[0]%2==0 and a[0] not in used);used.add(row)
                rid=len(keys)+1;omit=missing.get(rid);items=[];seen={parts[0].tobytes()};root=out/'pieces'/f'{rid:02d}';root.mkdir(parents=True,exist_ok=True);Image.fromarray(parts[0]).save(root/'anchor.png')
                for k in (1,2,3):
                    t=parts[k]
                    if k!=omit:items.append((k,row,x+k*W,t));seen.add(t.tobytes())
                    neg=sorted((p for p in pool if abs(p[0]-row)>=2),key=lambda p:float(np.mean((p[2][:,:5]<140)!=(t[:,:5]<140))))
                    rows=set();n=0;limit=(6 if k<3 else 5)+int(k==omit)
                    for ry,xx,p in neg:
                        if ry in rows or p.tobytes() in seen or np.array_equal(p,t):continue
                        items.append((None,ry,xx,p));rows.add(ry);seen.add(p.tobytes());n+=1
                        if n==limit:break
                    if n!=limit:raise ValueError((name,row,n))
                if len(items)!=20:raise ValueError(len(items))
                rng.shuffle(items);truth=['ABSENT']*3;meta=[]
                for idx,(k,ry,xx,p) in enumerate(items,1):
                    pid=f'P{idx:02d}';Image.fromarray(p).save(root/f'{pid}.png')
                    if k:truth[k-1]=pid
                    meta.append(dict(id=pid,row=ry,x=xx))
                keys.append(dict(root=rid,source=Path(name).name,anchor_row=row,anchor_x=x,truth=truth,missing=bool(omit),omitted_position=omit,kinds=kinds,pieces=meta))
    (out/'key.json').write_text(json.dumps(keys,indent=2))

def allocate(parents,ids,cost,arm):
    ranked=[sorted((x for x in ids if x not in p),key=lambda x:(cost[p[-1] if p else 'anchor',x],x)) for p in parents]
    if len(parents)==1:return [parents[0]+[x] for x in ranked[0][:12]]
    base={'dynamic':[1,1,1],'strong':[8,3,1],'protected':[6,1,1]}[arm]
    result=[p+[x] for p,ls,n in zip(parents,ranked,base) for x in ls[:n]]
    options=[]
    for j,(p,ls,n) in enumerate(zip(parents,ranked,base)):
        for i,x in enumerate(ls[n:],n):options.append((cost[p[-1],x]+.015*j,i,j,x))
    for _,_,j,x in sorted(options)[:12-len(result)]:result.append(parents[j]+[x])
    return result

def get_map(out,arm,step):
    return json.loads((out/('start_map.json' if step==1 else f'{arm}{step}_map.json')).read_text())

def read_judgments(out,arm,step,mp):
    tag='start' if step==1 else f'{arm}{step}';result={}
    for group in (1,2):
        rs=json.loads((out/f'{tag}_{group}.json').read_text())
        if sorted(r['root'] for r in rs)!=list(range((group-1)*9+1,group*9+1)):raise ValueError((tag,group))
        for r in rs:
            i=str(r['root']);rank=r['ranked']
            if len(rank)!=3 or len(set(rank))!=3 or any(k not in mp[i] for k in rank) or r['accept'] not in [rank[0],'NONE']:raise ValueError(r)
            result[i]=([mp[i][k] for k in rank],r)
    return result

def prepare(out,arm,step):
    out=Path(out);tag='start' if step==1 else f'{arm}{step}';dest=out/tag;dest.mkdir(parents=True,exist_ok=True)
    prev=read_judgments(out,arm,step-1,get_map(out,arm,step-1)) if step>1 else None
    data={};quotas={}
    for rid in range(1,N+1):
        i=str(rid);root=out/'pieces'/f'{rid:02d}';imgs=load(root);ids=sorted(set(imgs)-{'anchor'})
        cost={(a,b):features(imgs[a],imgs[b])[1] for a in imgs for b in ids if a!=b}
        parents=prev[i][0] if prev else [[]];opts=allocate(parents,ids,cost,arm)
        if len(opts)!=12 or len({tuple(p) for p in opts})!=12 or any(len(p)!=len(set(p)) for p in opts):raise ValueError(opts)
        quotas[i]=[sum(p[:-1]==par for p in opts) for par in parents]
        # Randomize labels by stage and root, same seed between arms.
        random.Random(SEED+rid*10+step*100).shuffle(opts);data[i]={chr(65+j):p for j,p in enumerate(opts)};panel(dest/f'{rid:02d}.png',root,opts)
    (out/f'{tag}_map.json').write_text(json.dumps(data,indent=2));(out/f'{tag}_quotas.json').write_text(json.dumps(quotas,indent=2))

def evaluate(out,docs):
    out=Path(out);docs=Path(docs);keys=json.loads((out/'key.json').read_text());rr=[]
    for arm in ['start']+ARMS:
        prev=None
        for step in ([1] if arm=='start' else [2,3]):
            if step==2:prev=read_judgments(out,arm,1,get_map(out,arm,1))
            mp=get_map(out,arm,step);result=read_judgments(out,arm,step,mp);tag='start' if step==1 else f'{arm}{step}'
            quotas=json.loads((out/f'{tag}_quotas.json').read_text())
            for k in keys:
                i=str(k['root']);rank,r=result[i];truth=k['truth'][:step];available='ABSENT' not in truth;offered=truth in mp[i].values();top1=truth==rank[0];top3=truth in rank
                parent_rank=prev[i][0].index(truth[:-1])+1 if step>1 and truth[:-1] in prev[i][0] else None
                q=quotas[i];correctq=q[parent_rank-1] if parent_rank else None;local_rank=None
                if parent_rank and available:
                    imgs=load(out/'pieces'/f'{int(i):02d}');p=truth[:-1];a=imgs[p[-1]]
                    ids=sorted((x for x in imgs if x!='anchor' and x not in p),key=lambda x:(features(a,imgs[x])[1],x))
                    local_rank=ids.index(truth[-1])+1
                rr.append(dict(arm=arm,root=i,source=k['source'],step=step,missing=int(k['missing']),available=int(available),offered=int(offered),top1=int(top1),top3=int(top3),accept=r['accept'],correct_accept=int(top1 and r['accept']!='NONE'),wrong_accept=int(not top1 and r['accept']!='NONE'),abstain=int(r['accept']=='NONE'),parent_rank=parent_rank or '',correct_parent_quota=correctq or '',local_rank=local_rank or '',quota='/'.join(map(str,q)),retained_parents=len(set(tuple(p[:-1]) for p in rank)),reason=r['reason'],ranked='|'.join('/'.join(p) for p in rank),truth='/'.join(truth)))
            prev=result
    with (docs/'decisions.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
    metrics=[]
    for arm in ['start']+ARMS:
        for step in ([1] if arm=='start' else [2,3]):
            for subset in ('all','complete','missing','unavailable'):
                rows=[r for r in rr if r['arm']==arm and r['step']==step and (subset=='all' or subset=='complete' and not r['missing'] or subset=='missing' and r['missing'] or subset=='unavailable' and not r['available'])]
                metrics.append(dict(arm=arm,step=step,subset=subset,n=len(rows),**{x:sum(r[x] for r in rows) for x in ('available','offered','top1','top3','correct_accept','wrong_accept','abstain')}))
    with (docs/'metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=metrics[0]);w.writeheader();w.writerows(metrics)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['generate','prepare','eval']);p.add_argument('--out',default='tmp09x');p.add_argument('--pack');p.add_argument('--docs',default='docs/S09x');p.add_argument('--arm',choices=ARMS,default='dynamic');p.add_argument('--step',type=int,choices=[1,2,3],default=1);a=p.parse_args()
    if a.action=='generate':generate(a.pack,a.out)
    elif a.action=='prepare':prepare(a.out,a.arm,a.step)
    else:evaluate(a.out,a.docs)
