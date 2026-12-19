"""Join sealed blind reviews with existing diagnostics; no key modification."""
import argparse,csv,json,hashlib,collections
from pathlib import Path
import numpy as np
from PIL import Image
import cv2
from key_s10ax import box
from geometry_s10bb4 import intersection
def load_reviews(f,expected):
    rows=list(csv.DictReader(f.open()));ids=[r['plansza'] for r in rows]
    assert len(ids)==len(set(ids)) and set(ids)==set(expected)
    assert all(r['ocena'] in ('confirmed','uncertain','rejected') and r['uzasadnienie'].strip() for r in rows)
    return {r['plansza']:r for r in rows}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def collision(folder,case,registrations=None):
    a,b=[np.array(Image.open(folder/'pieces'/f"{case[k]}.png").convert('RGBA'))[...,3]>=128 for k in ('src','dst')]
    if case['src_turn']:a=a[::-1,::-1].copy()
    if case['dst_turn']:b=b[::-1,::-1].copy()
    result=[]
    for i,view in enumerate(('original','reconstructed')):
        if registrations is None:
            v=case['references'][i];aa=a;bb=b;ap=(0,0);bp=(round(v['dx']),round(v['dy']))
        else:
            ra=registrations[case['src']][view][0];rb=registrations[case['dst']][view][0];s=(ra['scale']+rb['scale'])/2
            A=box(ra,(a.shape[1],a.shape[0]));B=box(rb,(b.shape[1],b.shape[0]))
            aa=cv2.resize(a.astype('uint8'),(max(1,round(a.shape[1]*ra['scale']/s)),max(1,round(a.shape[0]*ra['scale']/s))),interpolation=cv2.INTER_NEAREST)>0
            bb=cv2.resize(b.astype('uint8'),(max(1,round(b.shape[1]*rb['scale']/s)),max(1,round(b.shape[0]*rb['scale']/s))),interpolation=cv2.INTER_NEAREST)>0
            ap=(0,0);bp=tuple(np.rint((B[:2]-A[:2])/s).astype(int))
        result.append(intersection(aa,bb,ap,bp))
    return result
def run(root,out):
    p5review=root/'bb3/review/ocena_agent.csv';cr=root/'ba/reviewer/ocena_agent_s10bb4.csv'
    m=json.loads((root/'current/docs/S10bb3/review_mapping.json').read_text());d=json.loads((root/'bb3/diagnostic/diagnostic.json').read_text());rr=load_reviews(p5review,m)
    regs={q['id']:q for f in ('bb2/registration.json','bb2/expanded/registration.json','bb3/verification.json') for q in json.loads((root/f).read_text())['rows']}
    p5=[]
    for i,tag in sorted(m.items()):
        r=d[int(tag[1:])-1];c=collision(root/'ba/p5',r,regs)
        p5.append(dict(review_id=i,diag=tag,case=r,review=rr[i]['ocena'],reason=rr[i]['uzasadnienie'],collision=c,mask_collision=bool(r['mask_only_pass'] and max(c)<=.02)))
    mm=json.loads((root/'current/docs/S10ba/reviewer_mapping.json').read_text());key=json.loads((root/'current/docs/S10ax/key.json').read_text());rr2=load_reviews(cr,[r['review_id'] for r in mm])
    ctrl=[]
    for x in mm:
        i=x['review_id'];p=x['source_panel'];ds,case=p.split('_');r=next(q for q in key[ds] if q['case']==int(case.split('.')[0]));c=collision(root/ds,r)
        ctrl.append(dict(review_id=i,dataset=ds,case=r,review=rr2[i]['ocena'],reason=rr2[i]['uzasadnienie'],collision_equal_scale_approx=c,mask_collision_approx=bool(r['strict'] and max(c)<=.02)))
    result=dict(p5=p5,controls=ctrl,review_sha256=[digest(p5review),digest(cr)],p5_counts=dict(collections.Counter(r['review'] for r in p5)),control_counts=dict(collections.Counter(r['review'] for r in ctrl)),p5_mask_by_review={k:sum(r['review']==k and r['case']['mask_only_pass'] for r in p5) for k in ('confirmed','uncertain','rejected')},controls_strict_by_review={k:sum(r['review']==k and r['case']['strict'] for r in ctrl) for k in ('confirmed','uncertain','rejected')})
    out.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('p5','controls')})
    print([(r['diag'],r['review'],r['case']['mask_only_pass'],r['collision'],r['mask_collision']) for r in p5])
    print('control strict collision',sum(r['mask_collision_approx'] for r in ctrl), 'confirmed',sum(r['mask_collision_approx'] and r['review']=='confirmed' for r in ctrl))
def shifts(root,joined,out):
    from evaluate_s10ax import strict
    res=[]
    for v in joined['controls']:
        if v['review']!='confirmed':continue
        r=v['case']
        for d in (-45,-30,30,45):
            q=dict(r);q['references']=[dict(x,gap=x['gap']+d,dy=x['dy']+d) for x in r['references']]
            q['mask_gap']=[None if x is None else dict(x,**{k:x[k]+d for k in ('median','q10','q90')}) for x in r['mask_gap']]
            base=all(x['dy']>0 and x['overlap']>=.6 for x in q['references'])
            mask=base and strict(q);box=base and all(abs(x['gap'])<=20 for x in q['references']);col=collision(root/v['dataset'],q)
            res.append(dict(review=v['review_id'],dataset=v['dataset'],shift=d,box=box,old=box and mask,mask=mask,mask_collision_approx=mask and max(col)<=.02,collision_approx=col))
    s={k:sum(r[k] for r in res) for k in ('box','old','mask','mask_collision_approx')}
    out.write_text(json.dumps({'n':len(res),'passed':s,'rows':res},indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.root,a.out);shifts(a.root,json.loads(a.out.read_text()),a.out.with_name('physical_shift_controls.json'))
