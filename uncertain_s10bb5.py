"""Small physical-mask rank benchmark, separated by puzzle; no P5 or production model."""
import argparse,csv,hashlib,json,math,collections
from pathlib import Path
import cv2,numpy as np
from PIL import Image
from geometry_s10bb4 import intersection
SEED=51086
METHODS=('nominal','max3','mean3','max6','mean6')
def signed_gap(a,b,dx,dy):
    wa=a.shape[1];wb=b.shape[1]
    lo=max(0,dx);hi=min(wa,dx+wb)
    overlap=max(0,hi-lo)/min(wa,wb)
    if hi<=lo:return None,overlap
    aa=a[:,lo:hi];bb=b[:,lo-dx:hi-dx];ok=aa.any(0)&bb.any(0)
    if ok.sum()<.5*(hi-lo):return None,overlap
    bottom=a.shape[0]-aa[:,ok][::-1].argmax(0);top=bb[:,ok].argmax(0)+dy
    return (top-bottom).astype(float),overlap
def core(a):
    return cv2.erode(a.astype(np.uint8),np.ones((5,5),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)>0
def loss(a,b,ac,bc,dx,dy):
    if dy<=0:return 100.
    g,overlap=signed_gap(a,b,dx,dy)
    if g is None:return 100.
    med=float(np.median(g));q10,q90=np.quantile(g,[.1,.9]);mad=float(np.median(abs(g-med)))
    raw=intersection(a,b,(0,0),(dx,dy))
    co=intersection(ac,bc,(0,0),(dx,dy)) if ac.any() and bc.any() else raw
    return abs(med)/10+max(0,-14-q10)/14+max(0,q90-30)/30+mad/15+8*raw+12*co+3*max(0,.60-overlap)/.60
def view_scores(a,b,dx,dy):
    ac,bc=core(a),core(b);dx,dy=round(dx),round(dy);values={}
    for x in range(-6,7,3):
        for y in range(-6,7,3):
            values[x,y]=math.exp(-min(100,loss(a,b,ac,bc,dx+x,dy+y))-(x*x+y*y)/(2*6**2))
    result={'nominal':values[0,0]}
    for r in (3,6):
        vals=[v for (x,y),v in values.items() if abs(x)<=r and abs(y)<=r]
        result[f'max{r}']=max(vals);result[f'mean{r}']=float(np.mean(vals))
    return result
def candidate(a,b,refs,turns):
    ss=[]
    for t in turns:
        bb=b if not t else b[::-1,::-1].copy()
        views=[view_scores(a,bb,r['dx'],r['dy']) for r in refs]
        ss.append({k:float(np.mean([v[k] for v in views])) for k in METHODS})
    return {k:max(v[k] for v in ss) for k in METHODS}
def dataset(root):
    data={}
    for ds in ('p2','p3','p4'):
        f=root/ds
        data[ds]=[r for r in csv.DictReader((f/'pieces.csv').open()) if not int(r.get('review',0))]
    return data
def readmask(root,ds,r):
    p=root/ds/'pieces'/f"{r['id']}.png"
    if r.get('sha256'):assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
    return np.array(Image.open(p).convert('RGBA'))[...,3]>=128
def part(id):return int(hashlib.sha256(id.encode()).hexdigest()[-1],16)%2
def shape_distance(r,t):
    return abs(math.log(max(1,int(r['rect_w']))/max(1,int(t['rect_w']))))+abs(math.log(max(1,int(r['rect_h']))/max(1,int(t['rect_h']))))
def select_negatives(table,target,excluded,rng,partition):
    pool=[r for r in table if r['id'] not in excluded and (partition is None or part(r['id'])==partition)]
    pool.sort(key=lambda r:(shape_distance(r,target),r['id']))
    top=pool[:40]
    return [top[i] for i in rng.permutation(len(top))[:12]]
def rank(pos,neg):
    return 1+sum(x>pos+1e-12 for x in neg)+.5*sum(abs(x-pos)<=1e-12 for x in neg)
def metrics(rows,method,category='all'):
    ranks=[]
    for r in rows:
        n=[x['scores'][method] for x in r['negatives'] if category=='all' or x['category']==category]
        ranks.append(rank(r['positive'][method],n))
    return dict(n=len(ranks),mrr=float(np.mean([1/r for r in ranks])),top1=sum(r==1 for r in ranks),top3=sum(r<=3 for r in ranks),mean_rank=float(np.mean(ranks)),ranks=ranks)
def run(root,review,out):
    d=dataset(root);byid={ds:{r['id']:r for r in rr} for ds,rr in d.items()}
    joined=json.loads(review.read_text());ctrl=joined['controls'];excluded={r['case'][k] for r in ctrl for k in ('src','dst')}
    rng=np.random.default_rng(SEED);rows=[]
    for r in ctrl:
        if r['review']!='confirmed':continue
        ds=r['dataset'];q=r['case'];target=byid[ds][q['dst']];a=readmask(root,ds,byid[ds][q['src']]);b=readmask(root,ds,target)
        if q['src_turn']:a=a[::-1,::-1].copy()
        phase='test' if ds=='p4' else 'development';donor='p3' if ds in ('p2','p4') else 'p2'
        pos=candidate(a,b,q['references'],[q['dst_turn']]);neg=[]
        for cat,source,partition in [('substitution',ds,0 if phase=='development' else 1),('cross_puzzle',donor,1 if phase=='test' else 0)]:
            for z in select_negatives(d[source],target,excluded,rng,partition):
                mask=readmask(root,source,z);sc=candidate(a,mask,q['references'],[0,1])
                neg.append(dict(id=z['id'],dataset=source,category=cat,size_distance=shape_distance(z,target),scores=sc))
        rows.append(dict(review=r['review_id'],dataset=ds,phase=phase,src=q['src'],dst=q['dst'],positive=pos,negatives=neg));print(ds,r['review_id'],len(neg),flush=True)
    dev=[r for r in rows if r['phase']=='development'];test=[r for r in rows if r['phase']=='test']
    chosen=max(METHODS[1:],key=lambda k:metrics(dev,k)['mrr'])
    summary=dict(chosen=chosen,methods=list(METHODS),development={k:metrics(dev,k) for k in METHODS},test={k:metrics(test,k) for k in ('nominal',chosen)},categories={s:{k:{c:metrics(rr,k,c) for c in ('substitution','cross_puzzle')} for k in ('nominal',chosen)} for s,rr in [('development',dev),('test',test)]},negative_counts=dict(collections.Counter((r['phase']+'_'+n['category']) for r in rows for n in r['negatives'])),unique_neg_ids=len({n['id'] for r in rows for n in r['negatives']}),shared_neg_ids=len({n['id'] for r in dev for n in r['negatives']} & {n['id'] for r in test for n in r['negatives']}))
    out.mkdir(exist_ok=True,parents=True);(out/'rows.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','review','out'):p.add_argument(k,type=Path)
    a=p.parse_args();run(a.root,a.review,a.out)
