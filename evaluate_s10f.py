"""Post-freeze metrics for local selected shifts and chain purity."""
import argparse,json
from pathlib import Path
from physical_s10a import load_key
from evaluate_s10c import evaluate
from local_s10f import edge_set,group_inputs,shifted,geometry_dp
import numpy as np

def run(key,inventory,pred,ocr,initial,local,chain,chains,summary,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    data=sum([json.loads(Path(i).read_text()) for i in [initial,local,chain]],[])
    joined=out/'layouts.json';joined.write_text(json.dumps(data,indent=2))
    r=evaluate(key,joined)
    by={x['id']:x for x in load_key(key) if x['present']=='1'}
    index={(x['group'],x['arm'],x['rank']):x for x in r['layouts']}
    ss=json.loads(Path(summary).read_text());diag={}
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,initial,g)
        def correct(e):
            a,d,c=e;x,y=by[ids[a]],by[ids[c]];dy,dx=(0,1) if d=='RIGHT' else (1,0)
            return x['sheet']==y['sheet'] and (int(y['row'])-int(x['row']),int(y['col'])-int(x['col']))==(dy,dx)
        start=edge_set(b,len(ids));locks=start&acc
        # Diagnostic oracle: upper bounds within cyclic row shifts, never used in solver.
        n=len(ids);truthH=np.zeros((n+1,n+1));truthV=truthH.copy()
        for a in range(n):
            for c in range(n):
                truthH[a,c]=correct((a,'RIGHT',c));truthV[a,c]=correct((a,'DOWN',c))
        os=geometry_dp(b,truthH,truthV);ob=shifted(b,os)
        exact_bound=sum(max(sum(int(i!=n and int(by[ids[i]]['row'])==y+1 and int(by[ids[i]]['col'])==j+1) for j,i in enumerate(np.roll(b[0,y],s))) for s in range(6)) for y in range(6))
        diag[g]={'locks':len(locks),'locks_correct':sum(correct(e) for e in locks),'oracle_pairs_within_row_shifts':sum(correct(e) for e in edge_set(ob,n)),'oracle_positions_within_row_shifts':exact_bound}
        for arm,keyname in [(7,'geometry'),(8,'proposed'),(9,'protected')]:
            c=shifted(b,ss[g][keyname]);e=edge_set(c,len(ids));added=e-start;lost=start-e
            diag[g][str(arm)]={'changed_rows':sum(s!=0 for s in ss[g][keyname]),'added_edges':len(added),'added_correct':sum(correct(x)for x in added),'lost_edges':len(lost),'lost_correct':sum(correct(x)for x in lost),'protected_lost':len(locks-e)}
    cc=json.loads(Path(chains).read_text())['chains'];multi=[c for c in cc if len(c)>1]
    diag['C']={'chains':len(cc),'multi_chains':len(multi),'pieces_in_multi':sum(map(len,multi)),'pure_multi':sum(len({by[i]['sheet'] for i in c})==1 for c in multi),'longest':max(map(len,cc))}
    r['diagnostics']=diag;return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','inventory','pred','ocr','initial','local','chain','chains','summary','out']:p.add_argument(arg)
    a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2))
