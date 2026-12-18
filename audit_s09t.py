"""Diagnostic availability audit separate from frozen primary experiment."""
import json,csv,sys
from pathlib import Path
from basket_s09t import read
p=Path(sys.argv[1]);out=Path(sys.argv[2]);keys=json.loads((p/'key.json').read_text())
rows=[]
for arm in ['start','g2','b2','g3','b3','rescue','control']:
    m=json.loads((p/f'{arm}_map.json').read_text());d=read(p,arm)
    depth=1 if arm=='start' else 2 if arm.endswith('2') else 3
    for k in keys:
        i=k['root'];t=k['truth'][:depth];avail='ABSENT' not in t
        opts=list(m[str(i)].values());offered=t in opts
        retained=t in d[i][0][:1 if arm.startswith('g') else 3]
        rows.append(dict(arm=arm,root=i,depth=depth,available=int(avail),offered=int(offered),retained=int(retained),complete=int(not k['missing'])))
with (out/'availability.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for arm in ['start','g2','b2','g3','b3','rescue','control']:
    rr=[r for r in rows if r['arm']==arm];cc=[r for r in rr if r['complete']]
    print(arm,'available/offered/retained',*[sum(r[x] for r in rr) for x in ('available','offered','retained')],'complete',*[sum(r[x] for r in cc) for x in ('available','offered','retained')])
