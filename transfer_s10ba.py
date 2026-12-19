"""Separated transfer stages for P5. Predictions do not accept a key path.
Hashes bind artifacts, not reviewer identity or chronological ordering.
"""
import argparse,csv,json,math,time
from pathlib import Path
import numpy as np
from evaluate_s10ax import frozen,load,reverse,sha,strict
from generator_s10ay import make_profiles,pack,search,frozen_rerank
from merge_s10az import old_order,label_match

BUDGET=200;CAP=50
MODES=('old','fused')
TOP=(1,3,12,50)

def save(path,data):
    if path.exists():raise FileExistsError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2)+'\n')
    path.with_suffix(path.suffix+'.sha256').write_text(sha(path)+'  '+path.name+'\n')

def read_sealed(path):
    assert sha(path)==path.with_suffix(path.suffix+'.sha256').read_text().split()[0],f'checksum mismatch: {path.name}'
    return json.loads(path.read_text())

def pool(folder):
    rows=[r for r in csv.DictReader((folder/'pieces.csv').open()) if not int(r['review'])]
    ids=[r['id'] for r in rows];assert len(ids)==len(set(ids))
    return ids,sha(folder/'pieces.csv'),{r['id']:int(r['rect_w']) for r in rows},{r['id']:int(r['rect_h']) for r in rows}

def validate_key(key,ids):
    """Key v1 is a list of reference-derived physical pairs, including diagnostic pairs."""
    seen=set()
    for r in key:
        a,b=r['src'],r['dst'];assert a!=b and a in ids and b in ids
        assert type(r['src_turn']) is int and type(r['dst_turn']) is int and r['src_turn'] in (0,1) and r['dst_turn'] in (0,1)
        assert isinstance(r['group'],str) and r['group']
        pair=tuple(sorted((a,b)));assert pair not in seen;seen.add(pair)
        ref=r['references'];assert len(ref)==2
        for x in ref:
            assert all(math.isfinite(x[k]) for k in ('gap','overlap','dx','dy'))
            assert x['dy']>0 and abs(x['gap'])<=20 and x['overlap']>=.60
        assert abs(ref[0]['dx']-ref[1]['dx'])<=12
        for k in ('dx','dy'):assert abs(r[k]-np.mean([x[k] for x in ref]))<1e-6
        assert len(r['mask_gap'])==2
        assert r['review'] in ('confirmed','uncertain','rejected')
        assert r['strict']==strict(r)
    return key

def root_manifest(key,ids,digest):
    idx={v:i for i,v in enumerate(ids)}
    roots={2*idx[r['src']]+r['src_turn'] for r in key}|{2*idx[r['dst']]+(r['dst_turn']^1) for r in key}
    return {'scale':1,'pool_sha256':digest,'roots':sorted(roots)}

def export_roots(folder,key_path,out):
    ids,digest,_,_=pool(folder)
    key=validate_key(read_sealed(key_path),ids)
    save(out,root_manifest(key,ids,digest))

def verify_model(manifest):
    here=Path(__file__).parent
    for line in manifest.read_text().splitlines():
        digest,name=line.split()
        assert sha(here/name)==digest,f'model changed: {name}'

def predict(folder,roots_path,out,model_manifest):
    verify_model(model_manifest)
    request=read_sealed(roots_path)
    assert set(request)=={'scale','pool_sha256','roots'} and request['scale']==1
    ids,digest,_,_=pool(folder);assert request['pool_sha256']==digest
    roots=request['roots'];assert roots==sorted(set(roots)) and all(type(a) is int and 0<=a<2*len(ids) for a in roots)
    loaded,imgs,_,_=load(folder,1);assert loaded==ids
    B,T,colors=make_profiles(imgs);packed,pads=pack(T);ns=frozen()
    f,l=zip(*(ns['desc'](p) for p in T));f=np.stack(f);l=np.asarray(l)
    result={};t=time.monotonic()
    for i,a in enumerate(roots):
        s,_,_=search(a,B,T,packed,pads,colors)
        order=np.argsort(-s[2],kind='stable');fused=order[np.isfinite(s[2,order])][:BUDGET].tolist()
        old=old_order(a,B,f,l,ns)
        result[str(a)]={}
        for name,order in zip(MODES,(old,fused)):
            opts=frozen_rerank(a,order,B,T,ns,CAP)
            result[str(a)][name]={'order':order,'options':opts}
        if i%10==0:print(i+1,len(roots),round(time.monotonic()-t,1),flush=True)
    save(out,{'pool_sha256':digest,'roots_sha256':sha(roots_path),'model_manifest_sha256':sha(model_manifest),'predictions':result})

def validate_predictions(p,roots,ids):
    assert set(p)=={str(a) for a in roots}
    for a,modes in p.items():
        assert set(modes)==set(MODES)
        for d in modes.values():
            order=d['order'];opts=d['options']
            assert len(order)<=BUDGET and len(set(order))==len(order) and all(type(j) is int and 0<=j<2*len(ids) and j//2!=int(a)//2 for j in order)
            assert len(opts)<=CAP and len({j//2 for j,_,_,_ in opts})==len(opts)
            assert all(j in order and all(math.isfinite(float(x)) for x in (dx,dy,s)) for j,dx,dy,s in opts)
            assert all(opts[i][3]>=opts[i+1][3] for i in range(len(opts)-1))

def metrics(rows):
    out={}
    for mode in MODES:
        m=[r['modes'][mode] for r in rows]
        out[mode]={'directions':len(m),'orientation_in_pool':sum(x['orientation_in_pool'] for x in m),'id_in_pool':sum(x['id_in_pool'] for x in m)}
        for k in TOP:
            hits=[x['match'] for x in m if x['match'] and x['match']['rank']<=k]
            out[mode]['top'+str(k)]={'id':len(hits),'orientation':sum(x['orientation'] for x in hits),'aligned':sum(x['aligned'] for x in hits)}
        pairs=sorted({r['pair'] for r in rows})
        out[mode]['physical_pairs']=len(pairs)
        counts=[sum(bool(r['modes'][mode]['match'] and r['modes'][mode]['match']['aligned']) for r in rows if r['pair']==p) for p in pairs]
        out[mode]['pairs_either_direction']=sum(c>0 for c in counts)
        out[mode]['pairs_both_directions']=sum(c==2 for c in counts)
    return out

def evaluate(folder,key_path,roots_path,pred_path,out,model_manifest):
    verify_model(model_manifest)
    ids,digest,w,h=pool(folder);idx={v:i for i,v in enumerate(ids)}
    key=validate_key(read_sealed(key_path),ids)
    request=read_sealed(roots_path);assert request==root_manifest(key,ids,digest)
    pred=read_sealed(pred_path);assert pred['pool_sha256']==digest and pred['roots_sha256']==sha(roots_path) and pred['model_manifest_sha256']==sha(model_manifest)
    P=pred['predictions'];validate_predictions(P,request['roots'],ids)
    rows=[]
    for i,r in enumerate(key):
        for direction,q in enumerate([r,reverse(r,w,h)]):
            a=2*idx[q['src']]+q['src_turn'];j=2*idx[q['dst']]+q['dst_turn']
            row={'pair':i,'group':r['group'],'strict':r['strict'],'review':r['review'],'direction':direction,'modes':{}}
            for mode,d in P[str(a)].items():
                row['modes'][mode]={'orientation_in_pool':j in d['order'],'id_in_pool':any(b//2==j//2 for b in d['order']),'match':label_match(d['options'],j,q,1)}
            rows.append(row)
    confirmed=[r for r in rows if r['strict'] and r['review']=='confirmed']
    diagnostic=[r for r in rows if r['review']!='rejected']
    summary={'confirmed_strict':metrics(confirmed),'diagnostic':metrics(diagnostic),'groups':{g:metrics([r for r in confirmed if r['group']==g]) for g in sorted({r['group'] for r in confirmed})}}
    # No automatic claim of independent reviewer or promotion: those gates are external.
    n=len(confirmed);a=summary['confirmed_strict']['old'];b=summary['confirmed_strict']['fused']
    numerical=bool(n>=40 and len(summary['groups'])>=2 and b['top50']['aligned']/n>=.30 and (b['top50']['aligned']-a['top50']['aligned'])/n>=.10 and b['top12']['aligned']>=a['top12']['aligned'])
    save(out,{'key_sha256':sha(key_path),'predictions_sha256':sha(pred_path),'summary':summary,'rows':rows,'numerical_gate':numerical,'independent_review_gate':'external, not certified by code','promotion':False})

if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='stage',required=True)
    for name,args in [('roots',('folder','key','out')),('predict',('folder','roots','out','model_manifest')),('score',('folder','key','roots','pred','out','model_manifest'))]:
        q=sub.add_parser(name)
        for a in args:q.add_argument(a,type=Path)
    a=p.parse_args()
    if a.stage=='roots':export_roots(a.folder,a.key,a.out)
    elif a.stage=='predict':predict(a.folder,a.roots,a.out,a.model_manifest)
    else:evaluate(a.folder,a.key,a.roots,a.pred,a.out,a.model_manifest)
