"""Score frozen partial repairs and final beam; separate generation and selection."""
import argparse,json
from pathlib import Path
from physical_s10a import load_key
from evaluate_s10c import evaluate
from evaluate_s10i import edges
from feedback_s10e import read as read_csv
def run(key,pred,initial,candidates,finalmap,choices,out):
    read=lambda p:json.loads(Path(p).read_text());out=Path(out);out.mkdir(exist_ok=True,parents=True)
    m=read(finalmap);ch=read(choices);orig=read(candidates);records=read(initial)+list(x for v in orig.values() for x in v.values())+read(finalmap+'.layouts.json')
    for g in 'ABC':
        records+=list(m[g].values());rr=ch[g]['ranking'];assert len(rr)==min(3,len(m[g])) and len(set(rr))==len(rr) and set(rr)<=set(m[g])
        records+=[dict(m[g][lab],arm=48,rank=k+1) for k,lab in enumerate(rr)]
    joined=out/'layouts.json';joined.write_text(json.dumps(records,indent=2));r=evaluate(key,joined)
    by={x['id']:x for x in load_key(key) if x['present']=='1'}
    def real(e):
        a,d,b=e;x,y=by[a],by[b]
        return x['sheet']==y['sheet'] and (int(y['row'])-int(x['row']),int(y['col'])-int(x['col']))==({'RIGHT':(0,1),'DOWN':(1,0)}[d])
    acc={(p['from_id'],p['direction'],p['to_id']) for p in read_csv(pred) if p['accepted']=='1'}
    diag={}
    for g in 'ABC':
        parent=next(l for l in records if l['group']==g and l['arm']==3 and l['rank']==1)
        orig=edges(parent);locks=orig&acc;diag[g]={'locks':len(locks),'locks_correct':sum(real(e) for e in locks)}
        for arm in range(40,49):
            l=next(x for x in records if x['group']==g and x['arm']==arm and x['rank']==1);z=edges(l)
            diag[g][str(arm)]={'lost_locks':len(locks-z),'lost_true_locks':sum(real(e) for e in locks-z),'added_correct':sum(real(e) for e in z-orig),'lost_correct':sum(real(e) for e in orig-z)}
    r['changes']=diag;r['beam_oracles']={}
    for g in 'ABC':
        r['beam_oracles'][g]={}
        for arm in [3,30,47,48]:
            s=[x for x in r['layouts'] if x['group']==g and x['arm']==arm]
            r['beam_oracles'][g][str(arm)]={'best_pairs':max(x['correct_pairs'] for x in s),'best_positions':max(x['exact_positions'] for x in s)}
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','pred','initial','candidates','finalmap','choices','out']:p.add_argument(arg)
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
