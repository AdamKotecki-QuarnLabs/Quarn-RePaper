"""Final evaluator: acceptance sentinel corrected, positions and edges separated."""
import csv,json,sys
from pathlib import Path
from beam_s09s import ARMS,WIDTH,judgments

def evaluate(out):
    out=Path(out);key=json.loads((out/'key.json').read_text());rows=[];metrics=[]
    for arm in ARMS:
      for step in (1,2,3):
        mp=json.loads((out/f'{arm}{step}_map.json').read_text())
        d=judgments(out/f'{arm}{step}_judgments.json',len(key))
        for k in key:
            i=k['root'];r=d[i];rank=r['ranked'];m=mp[str(i)]
            if len(rank)!=WIDTH or len(set(rank))!=WIDTH or any(l not in m for l in rank):raise ValueError(r)
            accept=r['accept']
            if arm=='geometry' or step==1 and accept=='N':accept='NONE'
            if accept not in ['NONE',rank[0]]:raise ValueError(r)
            paths=[m[l] for l in rank];truth=k['correct'][:step]
            edges=lambda p:list(zip(['anchor']+p[:-1],p))
            rows.append(dict(arm=arm,step=step,root=i,source=k['source'],retained=int(truth in paths),top1=int(paths[0]==truth),correct_positions=sum(a==b for a,b in zip(paths[0],truth)),correct_edges=sum(a==b for a,b in zip(edges(paths[0]),edges(truth))),accept=accept,accepted_correct=int(accept!='NONE' and paths[0]==truth),accepted_wrong=int(accept!='NONE' and paths[0]!=truth),ranking='|'.join('/'.join(p) for p in paths),truth='/'.join(truth),reason=r.get('reason','')))
        rr=[r for r in rows if r['arm']==arm and r['step']==step]
        metrics.append(dict(arm=arm,step=step,roots=len(rr),retained=sum(r['retained'] for r in rr),top1=sum(r['top1'] for r in rr),correct_positions=sum(r['correct_positions'] for r in rr),correct_edges=sum(r['correct_edges'] for r in rr),accepted_correct=sum(r['accepted_correct'] for r in rr),accepted_wrong=sum(r['accepted_wrong'] for r in rr),candidates=len(rr)*(5 if step==1 else 15)))
    return rows,metrics
if __name__=='__main__':
    rows,metrics=evaluate(sys.argv[1])
    for name,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
        with (Path(sys.argv[2])/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    for m in metrics: print(m)
