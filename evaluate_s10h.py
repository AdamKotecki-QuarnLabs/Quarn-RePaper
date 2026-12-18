"""Post-freeze evaluation of two-round beam choices and chain evidence."""
import argparse,json
from pathlib import Path
from physical_s10a import load_key
from evaluate_s10c import evaluate
from feedback_s10e import read as read_csv
def run(key,pred,initial,map1,choice1,map2,choice2,chain,chains,out):
    read=lambda p:json.loads(Path(p).read_text())
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    records=read(initial)+read(chain);selected={}
    for rn,mp,choice in [(1,map1,choice1),(2,map2,choice2)]:
        m,ch=read(mp),read(choice);records+=read(mp+'.control.json')
        for g in 'AB':
            records+=list(m[g].values());rr=ch[g]['ranking'];assert len(rr)==3 and len(set(rr))==3 and set(rr)<=set(m[g])
            records+=[dict(m[g][lab],arm=27+rn,rank=k+1) for k,lab in enumerate(rr)]
    joined=out/'layouts.json';joined.write_text(json.dumps(records,indent=2));r=evaluate(key,joined)
    by={x['id']:x for x in load_key(key) if x['present']=='1'}
    diag={}
    for name,cc in read(chains).items():
        multi=[c for c in cc if len(c)>1];edges=[(a,b) for c in cc for a,b in zip(c,c[1:])]
        def true(a,b):
            x,y=by[a],by[b]
            return x['sheet']==y['sheet'] and x['row']==y['row'] and int(y['col'])==int(x['col'])+1
        diag[name]={'multi_chains':len(multi),'pieces_in_multi':sum(map(len,multi)),'pure_multi':sum(len({by[i]['sheet'] for i in c})==1 for c in multi),'longest':max(map(len,cc)),'edges':len(edges),'correct_edges':sum(true(a,b) for a,b in edges)}
    r['chains']=diag
    # Maxima over retained hypotheses are oracle metrics, not deployable results.
    summary={}
    for g in 'AB':
        summary[g]={}
        for arm in [3,21,22,23,24,28,29]:
            opts=[x for x in r['layouts'] if x['group']==g and x['arm']==arm]
            summary[g][str(arm)]={'top1':next(x for x in opts if x['rank']==1),'best_pairs':max(x['correct_pairs'] for x in opts),'best_positions':max(x['exact_positions'] for x in opts)}
    r['beam_summary']=summary
    def edges(l):
        z=set()
        for p in l['boards']:
            for y,row in enumerate(p):
                for x,a in enumerate(row):
                    if a is None:continue
                    for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)]:
                        if y+dy<6 and x+dx<6 and p[y+dy][x+dx] is not None:z.add((a,d,p[y+dy][x+dx]))
        return z
    acc={(p['from_id'],p['direction'],p['to_id']) for p in read_csv(pred) if p['accepted']=='1'}
    def real(e):
        a,d,b=e;x,y=by[a],by[b]
        return x['sheet']==y['sheet'] and (int(y['row'])-int(x['row']),int(y['col'])-int(x['col']))==({'RIGHT':(0,1),'DOWN':(1,0)}[d])
    d={}
    for g in 'AB':
        parent=next(l for l in records if l['group']==g and l['arm']==3 and l['rank']==1)
        orig=edges(parent);locks=orig&acc;d[g]={'locks':len(locks),'locks_correct':sum(real(e) for e in locks)}
        for arm in [23,24,28,29]:
            l=next(l for l in records if l['group']==g and l['arm']==arm and l['rank']==1);z=edges(l)
            d[g][str(arm)]={'lost_locks':len(locks-z),'added_correct':sum(real(e) for e in z-orig),'lost_correct':sum(real(e) for e in orig-z)}
    r['locks']=d
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','pred','initial','map1','choice1','map2','choice2','chain','chains','out']:p.add_argument(arg)
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
