"""Post-freeze scoring of matched beam arms and local edge changes."""
import argparse,json
from pathlib import Path
from evaluate_s10c import evaluate
from physical_s10a import load_key

def edges(l):
    return {(a,d,b[i+dy][j+dx]) for b in l['boards'] for i,row in enumerate(b) for j,a in enumerate(row) if a for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)] if i+dy<6 and j+dx<6 and b[i+dy][j+dx]}
def audit(key,root,baseline):
    p=Path(root);k={r['id']:r for r in load_key(key) if r['present']=='1'}
    def good(e):
        a,d,b=e;r=k[a];s=k[b]
        return r['sheet']==s['sheet'] and (int(s['row'])-int(r['row']),int(s['col'])-int(r['col']))==((0,1) if d=='RIGHT' else (1,0))
    base=[r for r in json.loads(Path(baseline).read_text()) if r['arm']==122]
    groups={'base':base}
    for st in ['r1','r2_control','r2_agent']:
        groups[st+'_control']=json.loads((p/st/'control.json').read_text())
        if (p/st/'selected.json').exists():groups[st+'_agent']=json.loads((p/st/'selected.json').read_text())
    out={};q=p/'score_input.json'
    for name,l in groups.items():
        q.write_text(json.dumps(l));m=evaluate(key,q)['layouts']
        out[name]=dict(rank=m,oracle={f:max(r[f] for r in m) for f in ('correct_pairs','exact_positions','correct_sheet')})
    for st,parents in [('r1',base),('r2_agent',groups.get('r1_agent',[]))]:
        selected=groups.get(st+'_agent',[])
        if selected:
            out[st+'_edge_audit']=[]
            for l in selected:
                old=edges(parents[l['parent']]);new=edges(l)
                add=new-old;drop=old-new
                out[st+'_edge_audit'].append(dict(label=l['label'],kind=l['kind'],added=len(add),added_true=sum(map(good,add)),removed=len(drop),removed_true=sum(map(good,drop))))
    q.unlink();return out
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('key');a.add_argument('root');a.add_argument('baseline');q=a.parse_args();print(json.dumps(audit(**vars(q)),indent=2))
