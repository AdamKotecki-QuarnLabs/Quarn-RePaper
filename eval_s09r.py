"""Metrics for blind five-way selection, explicit abstention, and top-three."""
import csv,json,sys
from pathlib import Path
LABELS='ABCDE'

def score(key,dec):
    present=[k for k in key if k['answer']!='N']; absent=[k for k in key if k['answer']=='N']
    return dict(n=len(key),present=len(present),absent=len(absent),
       top1=sum(dec[k['id']]['choice']==k['answer'] for k in present),
       top3=sum(k['answer'] in dec[k['id']]['ranked'] for k in present),
       rank1=sum(bool(dec[k['id']]['ranked']) and dec[k['id']]['ranked'][0]==k['answer'] for k in present),
       mean_rank_length=sum(len(dec[k['id']]['ranked']) for k in present)/len(present) if present else 0,
       present_abstain=sum(dec[k['id']]['choice']=='N' for k in present),
       absent_reject=sum(dec[k['id']]['choice']=='N' for k in absent),
       absent_false_accept=sum(dec[k['id']]['choice']!='N' for k in absent),
       accepted=sum(dec[k['id']]['choice']!='N' for k in key),
       correct_accepted=sum(dec[k['id']]['choice']==k['answer'] for k in present))
def evaluate(path):
    path=Path(path);key=json.loads((path/'key.json').read_text()); metrics=[];rows=[]
    for arm in ('geometry','full','local','ocr'):
        if arm=='geometry':
            raw=[]
            for k in key:
                rank=sorted(LABELS,key=lambda x:(k['costs'][LABELS.index(x)],x))[:3]
                raw.append(dict(id=k['id'],choice=rank[0],ranked=rank,evidence='stroke',reason='binary seam mismatch'))
        else:raw=json.loads((path/f'{arm}_judgments.json').read_text())
        d={int(r['id']):r for r in raw}
        if len(raw)!=len(key) or set(d)!={k['id'] for k in key}:raise ValueError('incomplete')
        for r in d.values():
            rank=r['ranked']
            if r['choice'] not in 'ABCDEN' or len(r['choice'])!=1 or len(rank)>3 or len(rank)!=len(set(rank)) or any(x not in LABELS or len(x)!=1 for x in rank):raise ValueError(r)
            if r['choice']!='N' and (not rank or r['choice']!=rank[0]):raise ValueError(r)
        for k in key:
            r=d[k['id']];rows.append(dict(arm=arm,id=k['id'],source=k['source'],kind=k['kind'],expected=k['answer'],choice=r['choice'],ranked=''.join(r['ranked']),evidence=r['evidence'],reason=r['reason']))
        for subset,ks in [('all',key),('ink',[k for k in key if k['kind']=='ink']),('gap',[k for k in key if k['kind']=='gap'])]+[(s,[k for k in key if k['source']==s]) for s in sorted({k['source'] for k in key})]:
            metrics.append(dict(arm=arm,subset=subset,**score(ks,d)))
    return rows,metrics
if __name__=='__main__':
    rows,metrics=evaluate(sys.argv[1]);out=Path(sys.argv[2])
    for name,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    for m in metrics:
        if m['subset'] in ('all','ink','gap'):print(m)
