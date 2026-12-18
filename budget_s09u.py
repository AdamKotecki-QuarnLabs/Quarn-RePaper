"""New digital baskets; equal budgets, separate proposal and judge recall."""
import argparse,csv,io,json,random,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from beam_s09s import lines_of,SOURCES
from basket_s09t import panel,choices,load
from context_s09r import seam_cost
SEED=9034
ARMS=['equal','moderate','strong','dynamic']
QUOTAS={'equal':[4,4,4],'moderate':[6,4,2],'strong':[8,3,1]}
LABELS='ABCDEFGHIJKL'
N=12

def generate(pack,extra,previous,out):
    out=Path(out);extra=Path(extra);rng=random.Random(SEED)
    excluded={}
    for k in json.loads((Path(previous)/'key.json').read_text()):
        excluded.setdefault(k['source'],set()).add(tuple(k['anchor']['line']))
    # Exactly two missing examples at each omitted position; random roots.
    missing=rng.sample(range(1,N+1),6);positions=[1,1,2,2,3,3];rng.shuffle(positions);missing=dict(zip(missing,positions))
    key=[]
    with zipfile.ZipFile(pack) as z:
      for src in SOURCES:
        im=Image.open(io.BytesIO(z.read(src)) if src in z.namelist() else extra/src).convert('L')
        arr,h,H,W,rows=lines_of(im);pool=[];anchors=[]
        for line,lo,hi,y in rows:
            for x in range(lo,hi-W+1,max(1,h//4)):
                p=arr[y:y+H,x:x+W]
                if (p<140).mean()>=.025:pool.append((line,x,y,p.copy()))
            if line in excluded.get(src,set()):continue
            for x in range(lo,hi-4*W+1,max(1,h//5)):
                p=arr[y:y+H,x:x+4*W]
                if min((p[:,j*W:(j+1)*W]<140).mean() for j in range(4))<.025:continue
                kinds=[]
                for b in (W,2*W,3*W):
                    ink=p[:,b-1:b+1]<140
                    kinds.append('ink' if (ink[:,0]&ink[:,1]).sum()>0 else 'gap' if not ink.any() else 'edge')
                if 'ink' in kinds and 'gap' in kinds:anchors.append((line,x,y,p.copy(),kinds))
        rng.shuffle(anchors);used=set()
        print(src,'new anchors',len(anchors),'pool',len(pool),flush=True)
        for _ in range(3):
            a=next(a for a in anchors if a[0] not in used);used.add(a[0])
            line,x,y,p,kinds=a;rid=len(key)+1;root=out/'pieces'/f'{rid:02d}';root.mkdir(parents=True,exist_ok=True)
            Image.fromarray(p[:,:W]).save(root/'anchor.png')
            omit=missing.get(rid);items=[];seen=set()
            for j in (1,2,3):
                true=p[:,j*W:(j+1)*W];n=max(2,h//3);ref=true[:,:n]<140
                if j!=omit:items.append((j,line,x+j*W,y,true));seen.add(true.tobytes())
                # 17 negatives for complete, 18 for missing, all in shared basket.
                needed=(6 if j in (1,2) else 5)+int(j==omit)
                candidates=sorted((q for q in pool if q[0]!=line),key=lambda q:float(np.mean((q[3][:,:n]<140)!=ref)))
                lines=set();count=0
                for l,xx,yy,pix in candidates:
                    if l in lines or pix.tobytes() in seen or np.array_equal(pix,true):continue
                    lines.add(l);seen.add(pix.tobytes());items.append((None,l,xx,yy,pix));count+=1
                    if count==needed:break
                if count!=needed:raise ValueError(src)
            if len(items)!=20:raise ValueError(len(items))
            rng.shuffle(items);truth=['ABSENT']*3;meta=[]
            for j,(pos,l,xx,yy,img) in enumerate(items,1):
                pid=f'P{j:02d}';Image.fromarray(img).save(root/f'{pid}.png')
                if pos:truth[pos-1]=pid
                meta.append(dict(id=pid,line=l,x=xx,y=yy))
            key.append(dict(root=rid,source=src,truth=truth,missing=bool(omit),omitted_position=omit,anchor=dict(line=line,x=x,y=y,W=W,H=H),kinds=kinds,pieces=meta))
    (out/'key.json').write_text(json.dumps(key,indent=2))

def select(root,parents,arm):
    if len(parents)!=3:raise ValueError('three parents required')
    ranked=[choices(root,p) for p in parents]
    if arm in QUOTAS:return [p+[i] for p,ls,n in zip(parents,ranked,QUOTAS[arm]) for i in ls[:n]],QUOTAS[arm]
    if arm!='dynamic':raise ValueError(arm)
    # Minimum one per parent; allocate nine more by global cost + rank prior.
    result=[p+[ls[0]] for p,ls in zip(parents,ranked)];q=[1,1,1];options=[]
    for j,(p,ls) in enumerate(zip(parents,ranked)):
        last=load(root,p)[-1]
        for local,pid in enumerate(ls[1:],1):
            right=np.asarray(Image.open(root/f'{pid}.png').convert('L'))
            options.append((seam_cost(last,right)+.015*j,local,j,pid))
    for _,_,j,pid in sorted(options)[:9]:
        result.append(parents[j]+[pid]);q[j]+=1
    return result,q

def read(out,arm):
    mp=json.loads((out/f'{arm}_map.json').read_text());raw=json.loads((out/f'{arm}_judgments.json').read_text());d={int(r['root']):r for r in raw}
    if set(d)!=set(range(1,N+1)) or len(raw)!=N:raise ValueError(arm)
    result={}
    for i,r in d.items():
        rank=r['ranked'];m=mp[str(i)]
        if len(rank)!=3 or len(set(rank))!=3 or any(x not in m for x in rank):raise ValueError(r)
        if r['accept'] not in ['NONE',rank[0]]:raise ValueError(r)
        result[i]=([m[x] for x in rank],r)
    return result

def prepare(out,arm):
    out=Path(out);keys=json.loads((out/'key.json').read_text());sub=out/arm;sub.mkdir(exist_ok=True);mp={};quotas={}
    if arm!='start':
        step=int(arm[-1]);name=arm[:-1]
        prev=read(out,'start' if step==2 else name+'2')
    for k in keys:
        i=k['root'];root=out/'pieces'/f'{i:02d}'
        if arm=='start':opts=[[x] for x in choices(root,[])[:12]];q=[12]
        else:opts,q=select(root,prev[i][0],name)
        if len(opts)!=12 or len(set(map(tuple,opts)))!=12:raise ValueError((arm,i))
        random.Random(SEED+100*(['start']+[x+str(s) for s in (2,3) for x in ARMS]).index(arm)+i).shuffle(opts)
        mp[str(i)]={LABELS[j]:p for j,p in enumerate(opts)};quotas[str(i)]=q
        panel(sub/f'{i:02d}.png',root,opts)
    (out/f'{arm}_map.json').write_text(json.dumps(mp,indent=2));(out/f'{arm}_quotas.json').write_text(json.dumps(quotas,indent=2))

def evaluate(out,docs):
    out=Path(out);docs=Path(docs);keys=json.loads((out/'key.json').read_text());rows=[];metrics=[]
    for arm in ['start']+[x+str(s) for s in (2,3) for x in ARMS]:
        result=read(out,arm);step=1 if arm=='start' else int(arm[-1]);mp=json.loads((out/f'{arm}_map.json').read_text());q=json.loads((out/f'{arm}_quotas.json').read_text())
        for k in keys:
            i=k['root'];paths,r=result[i];truth=k['truth'][:step];present='ABSENT' not in truth;offered=truth in mp[str(i)].values();top1=paths[0]==truth;retained=truth in paths
            rows.append(dict(arm=arm,root=i,step=step,source=k['source'],missing=int(k['missing']),prefix_available=int(present),offered=int(offered),
                top1=int(top1),retained=int(retained),accept=r['accept'],correct_accept=int(top1 and r['accept']!='NONE'),
                wrong_accept=int(not top1 and r['accept']!='NONE'),abstain=int(r['accept']=='NONE'),quota='/'.join(map(str,q[str(i)])),ranking='|'.join('/'.join(p) for p in paths),truth='/'.join(truth),reason=r['reason']))
        for subset in ['all','complete','missing']:
            rr=[r for r in rows if r['arm']==arm and (subset=='all' or bool(r['missing'])==(subset=='missing'))]
            metrics.append(dict(arm=arm,subset=subset,roots=len(rr),prefix_available=sum(r['prefix_available'] for r in rr),offered=sum(r['offered'] for r in rr),
                top1=sum(r['top1'] for r in rr),retained=sum(r['retained'] for r in rr),correct_accept=sum(r['correct_accept'] for r in rr),
                wrong_accept=sum(r['wrong_accept'] for r in rr),abstain=sum(r['abstain'] for r in rr)))
    for fn,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
        with (docs/fn).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    for m in metrics:print(m)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['generate','prepare','eval']);p.add_argument('out');p.add_argument('--pack');p.add_argument('--extra');p.add_argument('--previous');p.add_argument('--arm');p.add_argument('--docs');a=p.parse_args()
    if a.action=='generate':generate(a.pack,a.extra,a.previous,a.out)
    elif a.action=='prepare':prepare(a.out,a.arm)
    else:evaluate(a.out,a.docs)
