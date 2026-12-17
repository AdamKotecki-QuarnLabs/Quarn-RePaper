"""Reopen the secondary DARPA illustration after committing lists and compute coverage."""
from pathlib import Path
import hashlib,sys,csv,json
from score_s09c2 import physical
from score_s09c import write
from edges_s09a import read
from ends_s08l2 import parts
OUT=Path(__file__).parent/'docs/S09d'
def assess(folder):
    for line in (OUT/'darpa_frozen.sha256').read_text().splitlines():
        h,p=line.split()
        assert hashlib.sha256((OUT.parents[1]/p).read_bytes()).hexdigest()==h
    rows=read(OUT.parent/'S09c2/a_key.csv')
    signs,targets,xy=physical(rows)
    h={name:len(im) for name,im in parts(folder)}
    sizes={int(r['label']):h[r['region']] for r in rows}
    seq=[];metrics=[]
    for mode in ('soft','outline'):
        pred=read(OUT/(mode+'.csv'))
        by={(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):r for r in pred}
        for axis,a,b in sorted(targets):
            for i,j,back in ((a,b,0),(b,a,1)):
                side=('RL' if axis=='X' else 'BT')[signs[i]^back]
                turn=signs[i]^signs[j]
                q=by.get((i,j,side,turn))
                passed=error=''
                if q and axis=='X':
                    dy=int(q['lag'])-(sizes[b]-sizes[a] if back else 0)
                    error=round(.21*dy-(xy[b][1]-xy[a][1]),3)
                    passed=int(abs(error)<=6)
                seq.append(dict(mode=mode,axis=axis,a=a,b=b,src=i,dst=j,side=side,turn=turn,
                         rank=int(q['rank']) if q else 0,side_rank=int(q['side_rank']) if q else 0,
                         error=error,lag_ok=passed))
        for axis in ['X','Y','XY']:
            sub=[r for r in seq if r['mode']==mode and r['axis'] in axis]
            def count(k):return len({(r['a'],r['b']) for r in sub if r[k]})
            metrics.append(dict(mode=mode,axis=axis,n=len(sub),first=sum(r['rank']==1 for r in sub),
                  five=sum(r['rank']>0 for r in sub),side_first=sum(r['side_rank']==1 for r in sub),
                  side_five=sum(r['side_rank']>0 for r in sub),distinct=count('rank'),side_distinct=count('side_rank'),
                  five_aligned=sum(r['rank']>0 and r['lag_ok']==1 for r in sub) if axis=='X' else '',
                  side_five_aligned=sum(r['side_rank']>0 and r['lag_ok']==1 for r in sub) if axis=='X' else ''))
    write(OUT/'darpa.csv',metrics);write(OUT/'darpa_pairs.csv',seq)
if __name__=='__main__':assess(Path(sys.argv[1]))
