"""Generate panels from anonymized rankings, evaluate after judgments."""
import argparse,csv,json,random
from pathlib import Path
from propose_s09v import features,allocate,load
from basket_s09t import panel
ARMS=['edge','wide'];N=24;SEED=9036

def read_judgments(out,arm,step,mp):
    all_rows=[]
    for group in range(1,4):
        rows=json.loads((out/f'{arm}{step}_{group}.json').read_text())
        if sorted(r['root'] for r in rows)!=list(range((group-1)*8+1,group*8+1)):raise ValueError((arm,step,group))
        all_rows.extend(rows)
    result={}
    for r in all_rows:
        i=str(r['root']);rank=r['ranked']
        if len(rank)!=3 or len(set(rank))!=3 or any(k not in mp[i] for k in rank):raise ValueError(r)
        if r['accept'] not in [rank[0],'NONE']:raise ValueError(r)
        result[i]=([mp[i][k] for k in rank],r)
    return result

def get_map(source,out,arm,step):
    return json.loads((source/'blind_map.json').read_text())[arm] if step==1 else json.loads((out/f'{arm}{step}_map.json').read_text())

def prepare(source,out,arm,step):
    source=Path(source);out=Path(out);mp=get_map(source,out,arm,step-1)
    prev=read_judgments(out,arm,step-1,mp);ai=ARMS.index(arm);dest=out/f'{arm}{step}';dest.mkdir(parents=True,exist_ok=True);data={};quotas={}
    for i,(parents,r) in prev.items():
        root=source/'pieces'/f'{int(i):02d}';imgs=load(root);ids=sorted(set(imgs)-{'anchor'})
        cost={(a,b):features(imgs[a],imgs[b]) for a in imgs for b in ids if a!=b}
        opts=allocate(parents,ids,cost,ai)
        if len(opts)!=12 or len({tuple(p) for p in opts})!=12:raise ValueError(opts)
        quotas[i]=[sum(p[:-1]==par for p in opts) for par in parents]
        random.Random(SEED+int(i)*10+step*100+ai).shuffle(opts);data[i]={chr(65+j):p for j,p in enumerate(opts)};panel(dest/f'{int(i):02d}.png',root,opts)
    (out/f'{arm}{step}_map.json').write_text(json.dumps(data,indent=2));(out/f'{arm}{step}_quotas.json').write_text(json.dumps(quotas,indent=2))

def evaluate(source,out,docs):
    source=Path(source);out=Path(out);docs=Path(docs);keys=json.loads((source/'key.json').read_text());rr=[]
    for arm in ARMS:
        prev=None
        for step in (1,2,3):
            mp=get_map(source,out,arm,step);result=read_judgments(out,arm,step,mp)
            quotas=json.loads((out/f'{arm}{step}_quotas.json').read_text()) if step>1 else None
            for k in keys:
                i=str(k['root']);rank,r=result[i];truth=k['truth'][:step];available='ABSENT' not in truth;offered=truth in mp[i].values();top1=truth==rank[0];top3=truth in rank
                parent_rank=prev[i][0].index(truth[:-1])+1 if step>1 and truth[:-1] in prev[i][0] else None
                q=quotas[i] if quotas else [12];correctq=q[parent_rank-1] if parent_rank else None
                rr.append(dict(arm=arm,root=i,source=k['source'],step=step,missing=int(k['missing']),available=int(available),offered=int(offered),top1=int(top1),top3=int(top3),accept=r['accept'],correct_accept=int(top1 and r['accept']!='NONE'),wrong_accept=int(not top1 and r['accept']!='NONE'),abstain=int(r['accept']=='NONE'),parent_rank=parent_rank or '',correct_parent_quota=correctq or '',quota='/'.join(map(str,q)),reason=r['reason'],ranked='|'.join('/'.join(p) for p in rank),truth='/'.join(truth)))
            prev=result
    with (docs/'decisions.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
    metrics=[]
    for arm in ARMS:
        for step in (1,2,3):
            for subset in ('all','complete','missing','unavailable'):
                rows=[r for r in rr if r['arm']==arm and r['step']==step and (subset=='all' or subset=='complete' and not r['missing'] or subset=='missing' and r['missing'] or subset=='unavailable' and not r['available'])]
                metrics.append(dict(arm=arm,step=step,subset=subset,n=len(rows),**{x:sum(r[x] for r in rows) for x in ('available','offered','top1','top3','correct_accept','wrong_accept','abstain')}))
    with (docs/'metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=metrics[0]);w.writeheader();w.writerows(metrics)
def counterfactual(source,out,docs):
    """Retrospective fixed quotas on frozen Terra parents; not a new loop."""
    source=Path(source);out=Path(out);docs=Path(docs)
    keys=json.loads((source/'key.json').read_text());dec={(r['arm'],int(r['step']),int(r['root'])):r for r in csv.DictReader((docs/'decisions.csv').open())};rows=[]
    for arm in ARMS:
        for step in (2,3):
            prev=read_judgments(out,arm,step-1,get_map(source,out,arm,step-1))
            for k in keys:
                if k['missing']:continue
                i=str(k['root']);p=k['truth'][:step-1];t=k['truth'][step-1];parents=prev[i][0]
                if p not in parents:continue
                j=parents.index(p);imgs=load(source/'pieces'/f'{int(i):02d}');a=imgs[p[-1]];ai=ARMS.index(arm)
                ids=sorted((x for x in imgs if x!='anchor' and x not in p),key=lambda x:(features(a,imgs[x])[ai],x))
                rank=ids.index(t)+1;rr=dec[arm,step,int(i)]
                rows.append(dict(arm=arm,step=step,root=i,parent_rank=j+1,local_rank=rank,actual=int(rr['offered']),equal=int(rank<=4),moderate=int(rank<=[6,4,2][j]),protected=int(rank<=[6,3,3][j]),strong=int(rank<=[8,3,1][j])))
    with (docs/'counterfactual.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','eval']);p.add_argument('--source',default='tmp09v');p.add_argument('--out',default='tmp09w');p.add_argument('--docs',default='docs/S09w');p.add_argument('--arm',choices=ARMS);p.add_argument('--step',type=int,choices=[2,3]);a=p.parse_args()
    if a.action=='prepare':prepare(a.source,a.out,a.arm,a.step)
    else:
        evaluate(a.source,a.out,a.docs);counterfactual(a.source,a.out,a.docs)
