"""Evaluate frozen blind decisions against full origin key."""
import csv, json, math, sys
from pathlib import Path
from collections import Counter

def evaluate(path):
    path=Path(path)
    key=json.loads((path/'key.json').read_text())
    rows=[]; metrics=[]
    for arm in ('full','local'):
        raw=json.loads((path/f'{arm}_judgments.json').read_text())
        d={int(r['id']):r for r in raw}
        if len(raw)!=24 or set(d)!=set(range(1,25)): raise ValueError('incomplete judgments')
        for k in key:
            r=d[k['id']]
            if r['choice'] not in ('A','B','T'): raise ValueError('invalid choice')
            rows.append(dict(arm=arm,id=k['id'],source=k['source'],kind=k['kind'],
                             expected=k['answer'],choice=r['choice'],evidence=r['evidence'],reason=r['reason']))
        for subset in ('all','D2','Ranca'):
            klist=[k for k in key if k['kind']=='main' and (subset=='all' or k['source'].startswith(subset))]
            c=Counter('abstain' if d[k['id']]['choice']=='T' else 'correct' if d[k['id']]['choice']==k['answer'] else 'incorrect' for k in klist)
            n=len(klist); decided=c['correct']+c['incorrect']; correct=c['correct']
            metrics.append(dict(arm=arm,source=subset,n=n,correct=correct,incorrect=c['incorrect'],abstain=c['abstain'],
              accuracy_all=correct/n,accuracy_decided=correct/decided if decided else None,
              p_one_sided=sum(math.comb(decided,j) for j in range(correct,decided+1))/2**decided if decided else None,
              identical_T=sum(d[k['id']]['choice']=='T' for k in key if k['kind']=='identical') if subset=='all' else None,
              swap_consistent=sum(d[k['id']]['choice']=={'A':'B','B':'A','T':'T'}[d[k['base']]['choice']] for k in key if k['kind']=='swap') if subset=='all' else None))
    return rows,metrics
if __name__=='__main__':
    rows,metrics=evaluate(sys.argv[1])
    out=Path(sys.argv[2])
    for name,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
        with (out/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    print(json.dumps(metrics,indent=2))
