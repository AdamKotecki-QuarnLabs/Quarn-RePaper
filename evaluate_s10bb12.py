"""Private CUMCM evaluation; prediction and ranking files must already be frozen."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from evaluate_s10bb11 import layout_score,edges
from group_s10bb12 import ARMS
def evaluate(prior,pred,key):
    z=np.load(prior,allow_pickle=False);p=np.load(pred,allow_pickle=False);g=np.array(json.loads(key.read_text())['grid'])
    H,V=z['right'],z['down'];m=json.loads(pred.with_suffix('.json').read_text())
    out={}
    for arm,a in [('prior',z['refined'])]+[(k,p[k]) for k in ARMS]:
        out[arm]={'layouts':[layout_score(q,g,H,V) for q in a],
                  'union':sum(len(set.union(*(set(edges(q,ax)) for q in a))&set(edges(g,ax))) for ax in ('right','down'))}
    if 'ocr' in m:
        out['ocr_ranked']=[{'arm':k,'rank_geometry':i,'ocr':v,**out[k]['layouts'][i]} for k in ARMS for i,v in enumerate(m['ocr'][k])]
        out['ocr_ranked'].sort(key=lambda q:-q['ocr']['score'])
        k,i=m['ocr_selected'];out['ocr_selected']={'arm':k,'rank_geometry':i,**out[k]['layouts'][i]}
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('prior','pred','key','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps({'pred_sha256':hashlib.sha256(a.pred.read_bytes()).hexdigest(),'metadata_sha256':hashlib.sha256(a.pred.with_suffix('.json').read_bytes()).hexdigest(),'results':evaluate(a.prior,a.pred,a.key)},indent=2)+'\n')
