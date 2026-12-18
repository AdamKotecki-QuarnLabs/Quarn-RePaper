"""Score frozen global hypotheses against withheld custody key."""
import argparse,json,itertools
from collections import defaultdict
from pathlib import Path
from physical_s10a import load_key
def evaluate(key,layout_path,choices=None,map_path=None):
    rows=[r for r in load_key(key) if r['present']=='1']
    data=json.loads(Path(layout_path).read_text());result=[]
    by={r['id']:r for r in rows}
    at={(r['sheet'],int(r['row']),int(r['col'])):r['id'] for r in rows}
    def edge(a,b,d):
        r=by[a];s=by[b];dy,dx=(0,1) if d=='RIGHT' else (1,0)
        return r['sheet']==s['sheet'] and (int(s['row'])-int(r['row']),int(s['col'])-int(r['col']))==(dy,dx)
    true={g:sum((r['sheet'],int(r['row'])+dy,int(r['col'])+dx) in at for r in rows if r['group']==g for dy,dx in [(0,1),(1,0)]) for g in 'ABC'}
    for l in data:
        g=l['group'];sheets=sorted({r['sheet'] for r in rows if r['group']==g});boards=l['boards']
        ids=[a for b in boards for row in b for a in row if a]
        expected={r['id'] for r in rows if r['group']==g}
        if len(ids)!=len(set(ids)) or set(ids)!=expected:raise ValueError('invalid placement')
        n=correct=wrong_missing=wrong_cross=0;ed=set()
        for b in boards:
            if len(b)!=6 or any(len(row)!=6 for row in b):raise ValueError('shape')
            for i,row in enumerate(b):
                for j,a in enumerate(row):
                    if not a:continue
                    for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)]:
                        if i+dy>=6 or j+dx>=6:continue
                        c=b[i+dy][j+dx]
                        if not c:continue
                        n+=1;correct+=edge(a,c,d);ed.add((a,d,c))
                        if by[a]['sheet']!=by[c]['sheet']:wrong_cross+=1
                        if (by[a]['sheet'],int(by[a]['row'])+dy,int(by[a]['col'])+dx) not in at:wrong_missing+=1
        exact=sheet_hits=0
        for perm in itertools.permutations(sheets):
            score=sum(by[a]['sheet']==perm[k] and int(by[a]['row'])==i+1 and int(by[a]['col'])==j+1 for k,b in enumerate(boards)for i,row in enumerate(b)for j,a in enumerate(row)if a)
            sh=sum(by[a]['sheet']==perm[k] for k,b in enumerate(boards)for row in b for a in row if a)
            exact=max(exact,score);sheet_hits=max(sheet_hits,sh)
        result.append(dict(group=g,arm=l['arm'],rank=l['rank'],objective=l['objective'],pieces=len(ids),true_pairs=true[g],proposed_pairs=n,correct_pairs=correct,wrong_pairs=n-correct,wrong_cross_sheet=wrong_cross,wrong_missing_or_outer=wrong_missing,precision=correct/n if n else None,recall=correct/true[g],exact_positions=exact,correct_sheet=sheet_hits))
    # Top3 intersection is a diagnostic consistency criterion, not semantic proof.
    consensus={}
    for g in 'ABC':
        opts=[l for l in data if l['group']==g and l['arm']==3]
        es=[]
        for l in opts:
            z=set()
            for b in l['boards']:
                for i,row in enumerate(b):
                    for j,a in enumerate(row):
                        if not a:continue
                        for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)]:
                            if i+dy<6 and j+dx<6 and b[i+dy][j+dx]:z.add((a,d,b[i+dy][j+dx]))
            es.append(z)
        common=set.intersection(*es) if len(es)==3 else set()
        c=sum(edge(a,b,d) for a,d,b in common)
        consensus[g]={'hypotheses':len(es),'pairs':len(common),'correct':c,'wrong':len(common)-c,'true_pairs':true[g]}
    output=dict(layouts=result,consensus=consensus)
    if choices and map_path:
        choice=json.loads(Path(choices).read_text());mp=json.loads(Path(map_path).read_text());selected={}
        for g,label in choice.items():
            label=label['choice'] if isinstance(label,dict) else label
            if label=='NONE':selected[g]=None;continue
            k=mp[g][label]
            selected[g]=next(x for x in result if x['group']==g and x['arm']==3 and x['rank']==k)
        output['semantic_selected']=selected
    return output
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('key');p.add_argument('layouts');p.add_argument('--choices');p.add_argument('--mapping');a=p.parse_args()
    print(json.dumps(evaluate(a.key,a.layouts,a.choices,a.mapping),indent=2))
