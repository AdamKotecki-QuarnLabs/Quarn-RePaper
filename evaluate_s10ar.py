"""Evaluate frozen P4 predictions against a separately sealed partial key."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from evaluate_s10al import directions,verify

def evaluate(ids,pred,key,heights,tol=7):
    ix={k:i for i,k in enumerate(ids)}
    rr=[(ix[i.split(':')[0]]*2+int(i.split(':')[1]),ix[b]*2+v,l) for i,b,v,l in directions(key,heights)]
    metrics={}
    for mode,rs in pred.items():
        stats={}
        for k in (1,3,12):
            identity=[any(o['j']==b for o in rs[i][:k]) for i,b,l in rr]
            aligned=[any(o['j']==b and abs(o['lag']-l)<=tol for o in rs[i][:k]) for i,b,l in rr]
            stats[str(k)]=dict(identity=sum(identity),aligned=sum(aligned),pairs_any=sum(aligned[j] or aligned[j+1] for j in range(0,len(rr),2)),pairs_both=sum(aligned[j] and aligned[j+1] for j in range(0,len(rr),2)))
        metrics[mode]=stats
    return dict(pairs=len(key),directions=len(rr),roots=len({i for i,b,l in rr}),tolerance=tol,metrics=metrics)

def run(folder,keydir,out,old,new):
    verify(keydir,'key.sha256');verify(out,'predictions.sha256')
    verify(old,'model.sha256');verify(new,'model.sha256')
    j=json.loads((out/'predictions.json').read_text());ids=j['ids'];assert j['scale']==1
    assert all(x.startswith('P4-') for x in ids)
    # Dataset files were frozen in preceding sprint; inspect physical source IDs from all folds.
    for model in (old,new):
        for split in ('train','val','test'):
            with np.load(model/f'{split}.npz') as data:
                assert 'ids' in data.files
                assert not set(ids)&set(map(str,data['ids'].ravel()))
    key=json.loads((keydir/'key.json').read_text());assert len(key)>0
    heights={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())}
    result=evaluate(ids,j['predictions'],key,heights)
    result['candidate_variants']=j['count'];result['elapsed']=j['elapsed']
    result['sensitivity']={str(t):evaluate(ids,j['predictions'],key,heights,t)['metrics'] for t in (3.5,14,21)}
    (out/'evaluation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ('folder','keydir','out','old','new'):p.add_argument(x,type=Path)
    a=p.parse_args();run(a.folder,a.keydir,a.out,a.old,a.new)
