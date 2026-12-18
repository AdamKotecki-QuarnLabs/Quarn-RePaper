"""Score frozen row hypotheses and soft chain evidence against the independent key."""
import argparse,json
from pathlib import Path
import numpy as np
from physical_s10a import load_key
from evaluate_s10c import evaluate
from local_s10f import edge_set,group_inputs
from local_s10g import exact,permutations

def run(key,inventory,pred,ocr,initial,local,chain,chains,out):
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    data=sum([json.loads(Path(i).read_text()) for i in [initial,local,chain]],[])
    joined=out/'layouts.json';joined.write_text(json.dumps(data,indent=2))
    r=evaluate(key,joined);by={x['id']:x for x in load_key(key) if x['present']=='1'}
    def true(a,d,c):
        x,y=by[a],by[c];dy,dx=(0,1) if d=='RIGHT' else (1,0)
        return x['sheet']==y['sheet'] and (int(y['row'])-int(x['row']),int(y['col'])-int(x['col']))==(dy,dx)
    diag={}
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,initial,g)
        n=len(ids);ix={i:k for k,i in enumerate(ids)}
        def correct(e):
            a,d,c=e;return true(ids[a],d,ids[c])
        start=edge_set(b,n);locks=start&acc
        th=np.zeros_like(H);tv=np.zeros_like(V)
        for a in range(n):
            for c in range(n):th[a,c]=correct((a,'RIGHT',c));tv[a,c]=correct((a,'DOWN',c))
        ob=exact([permutations(row) for row in b[0]],th,tv)
        positions=sum(int(i!=n and int(by[ids[i]]['row'])==y+1) for y,row in enumerate(b[0]) for i in row)
        diag[g]={'locks':len(locks),'locks_correct':sum(correct(e) for e in locks),'oracle_pairs_within_row':sum(correct(e) for e in edge_set(ob,n)),'oracle_positions_within_row':positions}
        for l in data:
            if l['group']!=g or l['arm']<12:continue
            c=np.array([[[n if i is None else ix[i] for i in row] for row in p] for p in l['boards']]);e=edge_set(c,n)
            diag[g][str(l['arm'])]={'changed_rows':int(np.any(c!=b,axis=2).sum()),'added_correct':sum(correct(x) for x in e-start),'lost_correct':sum(correct(x) for x in start-e),'lost_locks':len(locks-e)}
    diag['C']={}
    for name,cc in json.loads(Path(chains).read_text()).items():
        multi=[c for c in cc if len(c)>1];edges=[(a,b) for c in cc for a,b in zip(c,c[1:])]
        diag['C'][name]={'chains':len(cc),'multi_chains':len(multi),'pieces_in_multi':sum(map(len,multi)),'pure_multi':sum(len({by[i]['sheet'] for i in c})==1 for c in multi),'longest':max(map(len,cc)),'edges':len(edges),'correct_edges':sum(true(a,'RIGHT',b) for a,b in edges)}
    r['diagnostics']=diag;return r

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','inventory','pred','ocr','initial','local','chain','chains','out']:p.add_argument(arg)
    print(json.dumps(run(**vars(p.parse_args())),indent=2))
