"""Post-freeze metrics: selected vs lock-only vs independent changed-seam gate."""
import argparse,json
from pathlib import Path
from physical_s10a import load_key
from evaluate_s10c import evaluate
from feedback_s10e import read as read_csv

def edges(l):
    z=set()
    for p in l['boards']:
        for y,row in enumerate(p):
            for x,a in enumerate(row):
                if a is None:continue
                for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)]:
                    if y+dy<6 and x+dx<6 and p[y+dy][x+dx] is not None:z.add((a,d,p[y+dy][x+dx]))
    return z

def run(key,pred,initial,mapfile,choices,gate,out):
    read=lambda p:json.loads(Path(p).read_text());out=Path(out);out.mkdir(exist_ok=True,parents=True)
    m=read(mapfile);ch=read(choices);chain=read(mapfile+'.chain.json');records=read(initial)+read(mapfile+'.control.json')+chain['warm_geometry']+chain['warm_chain']+read(gate)
    for g in 'ABC':
        records+=list(m[g].values());records+=[dict(m[g][lab],arm=37,rank=k+1) for k,lab in enumerate(ch[g]['ranking'])]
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
        for arm in [33,34,35,36,38,39]:
            l=next(l for l in records if l['group']==g and l['arm']==arm and l['rank']==1);z=edges(l)
            diag[g][str(arm)]={'lost_locks':len(locks-z),'added':len(z-orig),'lost':len(orig-z),'added_correct':sum(real(e) for e in z-orig),'lost_correct':sum(real(e) for e in orig-z)}
    r['changes']=diag
    cc=chain['chains'];multi=[c for c in cc if len(c)>1];ee=[(a,'RIGHT',b) for c in cc for a,b in zip(c,c[1:])]
    r['chains']={'multi_chains':len(multi),'pieces_in_multi':sum(map(len,multi)),'pure_multi':sum(len({by[i]['sheet'] for i in c})==1 for c in multi),'longest':max(map(len,cc)),'edges':len(ee),'correct_edges':sum(real(e) for e in ee)}
    r['beam_oracles']={}
    for g in 'ABC':
        r['beam_oracles'][g]={}
        for arm in [3,30,33,37]:
            s=[x for x in r['layouts'] if x['group']==g and x['arm']==arm]
            r['beam_oracles'][g][str(arm)]={'best_pairs':max(x['correct_pairs'] for x in s),'best_positions':max(x['exact_positions'] for x in s)}
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','pred','initial','mapfile','choices','gate','out']:p.add_argument(arg)
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
