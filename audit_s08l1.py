"""Re-score frozen predictions as a sensitivity check only. No re-training."""
import sys,gzip,collections
from pathlib import Path
import numpy as np
from context_s08l1 import OUT,jobs,panel,save,readrows,verify_lock,verify
from audit_s08l import report,counts

def valid(r):
    return r['usable']=='1'

def summarize(rows,g,d):
    return dict(group=g,doc=d,old=len(rows),
                **{k:sum(r['status']==k for r in rows) for k in ['near','displaced','split','uncertain','unresolved']},
                reviewed=sum(map(valid,rows)),pixels=sum(int(r['pixels']) for r in rows if valid(r)),
                revised_displaced=sum(valid(r) and r['status']=='displaced' for r in rows))

def run(source,raw,folder):
    folder=Path(folder);verify(source);verify_lock(folder)
    summary=[];lookup={}
    OUT.mkdir(exist_ok=True)
    for g in ('D2','D3'):
        path=folder/f'{g}_audit.csv'
        allrows=readrows(path)
        # Keep the more compact, reproducible audit log in the repository.
        (OUT/f'{g}_audit.csv.gz').write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        summary.append(summarize(allrows,g,'ALL'))
        for d in sorted(set(r['doc'] for r in allrows)):
            rows=[r for r in allrows if r['doc']==d]
            summary.append(summarize(rows,g,d))
            lookup[g,d]=rows
    save(OUT/'summary.csv',summary)
    score=[];sens=collections.defaultdict(list)
    for job in jobs(source,raw,folder):
        row=job[3];g,d=row['group'],row['doc']
        if g!='D2':
            continue
        _,_,aligned=panel(*job[:-1])
        rows=lookup[g,d]
        path=folder/f'{g}_{d}.npz'
        a=dict(np.load(path));old=dict(np.load(path.with_suffix('.ref.npz')))
        pred=dict(np.load(path.with_suffix('.pred.npz')))
        assert [int(r['window']) for r in rows]==np.flatnonzero(old['ok']).tolist()
        keep=[r for r in rows if valid(r)]
        idx=np.array([int(r['window']) for r in keep],int)
        target=a['T'][idx]
        for name in ['linear','direct','diffusion']:
            p=(pred[name][idx]>=.5)[target]
            for where in ('old','new','left','right'):
                labels=[]
                for r in keep:
                    x=int(r['x'])+int(r[where+'_x'])
                    y=int(r['y'])+int(r[where+'_y'])
                    labels.append(aligned[y:y+32,x:x+32])
                Y=np.array(labels,dtype=np.uint8).reshape(-1,32,32)
                if where=='old':
                    assert np.array_equal(old['Y'][idx],Y)
                result=counts(p,Y[target]<160)
                sens[where,name].append(result)
                score.append(dict(doc=d,reference=where,method=name,**report(result)))
    save(OUT/'sensitivity.csv',[dict(doc='ALL',reference=k,method=m,**report(np.sum(v,0)))
                                for (k,m),v in sens.items()]+score)

if __name__=='__main__':
    run(*sys.argv[1:])
