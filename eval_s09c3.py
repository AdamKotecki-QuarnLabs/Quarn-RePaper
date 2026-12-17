"""Score open sorting and joins separately from five-choice recognition."""
from trial_s09c3 import OUT,maskmap,savecsv,sha
from basket_s09c2 import parse
import score_s09c2 as prior
from collections import defaultdict, Counter
import csv, json, re, sys, numpy as np
from pathlib import Path
from unittest.mock import patch

def read(name):
    with (OUT/name).open() as f:return list(csv.DictReader(f))

def verify(root):
    for line in (OUT/'locked.sha256').read_text().splitlines():
        h,path=line.split()
        assert sha(OUT.parents[1]/path)==h,path
    for folder,files in [('puzzle_c',json.loads((OUT/'../S09c2/c_hashes.json').read_text())),
                         ('trial_e',json.loads((OUT/'plates.json').read_text())['hashes']),
                         ('trial_f',json.loads((OUT/'choices.json').read_text()))]:
        for name,val in files.items():assert sha(root/folder/name)==val,name

def labels(text,n):
    groups=defaultdict(set)
    for line in text.splitlines():
        m=re.fullmatch(r'([A-Z])\s+([0-9 ]+)',line.strip())
        if m:
            for k in map(int,m[2].split()):groups[k].add(m[1])
    invalid=sorted(k for k,v in groups.items() if not 1<=k<=n or len(v)>1)
    return [next(iter(groups[k])) if k in groups and k not in invalid else '.' for k in range(1,n+1)],invalid

def decisions(text):
    data={}
    for i,letter,accept in re.findall(r'(?m)^\s*(\d+)\s+([A-E])([+-])\s*$',text.replace('−','-')):
        assert int(i) not in data
        data[int(i)]=letter+accept
    assert sorted(data)==list(range(1,41)),sorted(data)
    return [data[i] for i in range(1,41)]

def measure(keys,ans):
    assert len(keys)==len(ans)
    present=np.array([k!='-' for k in keys])
    ok=np.array([k==v[0] for k,v in zip(keys,ans)])
    accepted=np.array([v[1]=='+' for v in ans])
    return dict(present=int(sum(present)),missing=int(sum(~present)),top=int(sum(ok)),hit=int(sum(ok&accepted)),
                accepted=int(sum(accepted)),wrong=int(sum(~ok&accepted)),missing_rejected=int(sum(~present&~accepted)),
                present_rejected=int(sum(present&~accepted)),correct_decisions=int(sum((ok&accepted)|(~present&~accepted))))

def local():
    rows=read('choices.csv')
    keys=[row['truth'] for row in rows]
    predictions={t:decisions((OUT/(t+'_f.txt')).read_text()) for t in ('astra','terra') if (OUT/(t+'_f.txt')).exists()}
    predictions['pixel']=[min('ABCDE',key=lambda l:float(row['mad_'+l]))+'+' for row in rows]
    if 'terra' in predictions and 'astra' in predictions:
        for t in ('terra','astra'):
            predictions[t+'_pixel']=[x[0]+('+' if x[1]=='+' and x[0]==y[0] else '-') for x,y in zip(predictions[t],predictions['pixel'])]
        predictions['both']=[x[0]+('+' if x[1]=='+' and x==y else '-') for x,y in zip(predictions['astra'],predictions['terra'])]
    savecsv(OUT/'comparison.csv',[dict(id=j+1,page=r['doc'],truth=r['truth'],**{t:v[j] for t,v in predictions.items()}) for j,r in enumerate(rows)])
    return {t:measure(keys,v) for t,v in predictions.items()}

def scan():
    rows=read('key.csv')
    old=read('../S09c2/c_key.csv')
    t=(OUT/'terra_c.txt').read_text()
    groups,invalid=parse(t)
    observed=[int(s) for s in re.findall(r'\d+',t.split('**')[1])]
    stats=dict(assigned=len(groups)-groups.count('.'),rejected_lines=len(invalid),
               noted=observed,origins=dict(Counter(old[i-1]['doc'] for i in observed)))
    out={'control':stats,'local':local()}
    shape=tuple(json.loads((OUT/'plates.json').read_text())['shape'])
    with patch.object(prior,'cut',lambda:maskmap(shape)),patch.object(prior,'OUT',OUT):
        sign,target=prior.simulated(rows)
        out['contacts']=dict(Counter(d for d,i,j in target))
        out['printed']=sum(int(r['ink'])>=100 for r in rows)
        for t in ('astra','terra'):
            f=OUT/(t+'_e.txt')
            if not f.exists():continue
            text=f.read_text()
            g,bad=labels(text,len(rows))
            s,_=prior.score_groups(rows,g,bad)
            a=prior.evaluate(t,rows,prior.edges(text))
            out[t]=dict(sorting=s,joins=a)
    (OUT/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(out['control'],out['local'],out['contacts'],out['printed'])
    for t in ('astra','terra'):
        if t in out:print(t,out[t]['sorting']['all'],out[t]['sorting']['chance_hits'],out[t]['joins']['XY'])
if __name__=='__main__':
    if len(sys.argv)>1:verify(Path(sys.argv[1]))
    scan()
