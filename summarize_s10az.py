"""Metrics for fixed budget lane comparison; grouping by physical pairs prevents overclaiming independence."""
import json
from pathlib import Path
from merge_s10az import LANES
def hit(r,mode,k=50,field='aligned'):
    x=r['modes'][mode]['match']
    return bool(x and x['rank']<=k and (field=='id' or x[field]))
def summarize(rows):
    results={}
    for mode in LANES:
        y={'n':len(rows),'budget_min':min(r['modes'][mode]['budget_used'] for r in rows),'budget_max':max(r['modes'][mode]['budget_used'] for r in rows)}
        for field in ('id_in_pool','orientation_in_pool'):y[field]=sum(r['modes'][mode][field] for r in rows)
        for k in (1,3,4,12,50):y['top'+str(k)]={f:sum(hit(r,mode,k,f) for r in rows) for f in ('id','orientation','aligned')}
        for c in ('old','fused'):
            y['vs_'+c]={'retained':sum(hit(r,c) and hit(r,mode) for r in rows),'lost':sum(hit(r,c) and not hit(r,mode) for r in rows),'gained':sum(not hit(r,c) and hit(r,mode) for r in rows)}
        y['vs_union']={'retained':sum((hit(r,'old') or hit(r,'fused')) and hit(r,mode) for r in rows),
                       'lost':sum((hit(r,'old') or hit(r,'fused')) and not hit(r,mode) for r in rows),
                       'gained':sum(not (hit(r,'old') or hit(r,'fused')) and hit(r,mode) for r in rows)}
        results[mode]=y
    union={'orientation_in_pool':sum(r['modes']['old']['orientation_in_pool'] or r['modes']['fused']['orientation_in_pool'] for r in rows),'aligned':sum(hit(r,'old') or hit(r,'fused') for r in rows)}
    return {'modes':results,'union_diagnostic':union}
def main(root):
    d=json.loads((root/'results.json').read_text())
    output={}
    for scope in (*d,'total'):
        rs=d[scope]['rows'] if scope!='total' else [r for ds in d.values() for r in ds['rows']]
        output[scope]={g:summarize([r for r in rs if g=='all' or r['strict']]) for g in ('strict','all')}
    (root/'summary.json').write_text(json.dumps(output,indent=2)+'\n')
    for g,v in output['total'].items():
        print(g,'union',v['union_diagnostic'])
        for m,r in v['modes'].items():
            print(m,r['n'],r['orientation_in_pool'],[list(r['top'+str(k)].values()) for k in (1,3,4,12,50)],'vsUnion',r['vs_union'])
    for scope in d:
        print(scope,[(m,r['top50']['aligned']) for m,r in output[scope]['strict']['modes'].items()])
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]))
