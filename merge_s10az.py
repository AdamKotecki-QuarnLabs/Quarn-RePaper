"""Fixed-budget multi-lane perpendicular retrieval. No target labels in merging or scoring."""
import json,time
from pathlib import Path
import numpy as np
from evaluate_s10ax import frozen,load,reverse,sha
from generator_s10ay import make_profiles,frozen_rerank

LANES={'old':(200,0,0),'fused':(0,200,0),'balanced':(100,100,0),
       'old_heavy':(150,50,0),'fused_heavy':(50,150,0),'three_lane':(50,100,50)}

def merge(lists,quotas,budget=200):
    if len(lists)!=len(quotas) or sum(quotas)!=budget or min(quotas)<0:raise ValueError('invalid budget')
    result=[];seen=set();p=[0]*len(lists)
    def accept(j):
        j=int(j)
        if j not in seen:
            seen.add(j);result.append(j)
    for i,(l,q) in enumerate(zip(lists,quotas)):
        p[i]=min(q,len(l))
        for j in l[:p[i]]:accept(j)
    # Prefixes count ranks rather than duplicate slots; refill alternating lanes.
    while len(result)<budget:
        moved=False
        for i,l in enumerate(lists):
            if not quotas[i]:continue
            while p[i]<len(l) and l[p[i]] in seen:p[i]+=1
            if p[i]<len(l):
                accept(l[p[i]]);p[i]+=1;moved=True
                if len(result)==budget:break
        if not moved:break
    return result

def old_order(a,B,f,l,ns):
    v,n=ns['desc'](B[a])
    if n<8:return []
    dist=np.mean((f-v)**2,axis=1)+.30*np.abs(np.log(np.maximum(l,1)/n))
    dist[(l<8)|(np.arange(len(l))//2==a//2)]=np.inf
    return np.argsort(dist,kind='stable')[np.isfinite(dist[np.argsort(dist,kind='stable')])][:200].tolist()

def label_match(options,j,q,scale):
    for i,(b,x,y,s) in enumerate(options,1):
        if b//2==j//2:
            ex,ey=abs(x/scale-q['dx']),abs(y/scale-q['dy'])
            return {'rank':i,'orientation':bool(b==j),'aligned':bool(b==j and ex<=10 and ey<=15),'dx_error':ex,'dy_error':ey,'dx':x/scale,'dy':y/scale,'score':float(s)}
    return None

def make_pred(a,B,T,old,fused,paper,ns):
    lanes=(old,fused,paper)
    preds={}
    for mode,quotas in LANES.items():
        order=merge(lanes,quotas)
        assert len(order)<=200 and len(set(order))==len(order)
        opts=frozen_rerank(a,order,B,T,ns,50)
        preds[mode]={'order':order,'options':opts}
    return preds

def run(root,prior,folders):
    p=prior/'key.json';assert sha(p)==(prior/'key.sha256').read_text().split()[0]
    keys=json.loads(p.read_text());out={};t0=time.monotonic()
    baseline=json.loads((Path(__file__).parent/'docs/S10ax/results.json').read_text())
    for ds,folder,scale in zip(('p2','p3','p4'),folders,(.5,1,1)):
        prior_path=prior/f'{ds}_predictions.json'
        assert sha(prior_path)==(prior/f'{ds}_predictions.sha256').read_text().split()[0]
        saved=json.loads(prior_path.read_text())
        ids,imgs,w,h=load(folder,scale);assert ids==saved['ids'] and scale==saved['scale']
        idx={v:i for i,v in enumerate(ids)};B,T,_=make_profiles(imgs);ns=frozen()
        f,l=zip(*(ns['desc'](p) for p in T));f=np.stack(f);l=np.asarray(l)
        preds={}
        for i,(k,d) in enumerate(saved['roots'].items()):
            a=int(k)
            old=old_order(a,B,f,l,ns)
            pred=make_pred(a,B,T,old,d['fused']['oriented_order'],d['paper']['oriented_order'],ns)
            assert [list(x) for x in pred['fused']['options']]==d['fused']['predictions']['200']['frozen']
            preds[k]=pred
            if i%4==0:print(ds,i+1,len(saved['roots']),round(time.monotonic()-t0,1),flush=True)
        po=root/f'{ds}_predictions.json';po.write_text(json.dumps({'ids':ids,'scale':scale,'roots':preds},separators=(',',':'))+'\n')
        (root/f'{ds}_predictions.sha256').write_text(sha(po)+'  '+po.name+'\n')
        rows=[]
        for r in keys[ds]:
            for direction,q in enumerate([r,reverse(r,w,h)]):
                a=2*idx[q['src']]+q['src_turn'];j=2*idx[q['dst']]+q['dst_turn']
                row=dict(case=r['case'],direction=direction,strict=r['strict'],src=q['src'],dst=q['dst'],modes={})
                for mode,pred in preds[str(a)].items():
                    order=pred['order']
                    row['modes'][mode]={'budget_used':len(order),'orientation_in_pool':j in order,'id_in_pool':any(b//2==j//2 for b in order),'match':label_match(pred['options'],j,q,scale)}
                old=next(x for x in baseline[ds]['rows'] if x['case']==r['case'] and x['direction']==direction)
                assert row['modes']['old']['match']==old['wide'],(ds,r['case'],direction)
                rows.append(row)
        out[ds]={'pool':len(ids),'roots':len(preds),'rows':rows}
        print(ds,'done',round(time.monotonic()-t0,1),flush=True)
    (root/'results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]),Path(sys.argv[2]),[Path(p) for p in sys.argv[3:]])
