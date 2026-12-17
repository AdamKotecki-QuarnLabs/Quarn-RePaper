"""Reconcile paired experiments and keep the individual observations."""
import csv
import gzip
import io
from pathlib import Path
import shutil
import sys
from collections import Counter
from run_s08h import ARMS,save
from neighbours_s08h import STATES
from report_s08f import read

KEY=('template','batch','doc','row','col')
CORNER=KEY+('dx','dy')
OPTIONS=STATES+('far2','near5','far5')


def key(row,fields=KEY):
    return tuple(row[k] for k in fields)


def require(ok):
    if not ok:
        raise ValueError("Incomplete or inconsistent experiment")


def pack(path,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    path.write_bytes(gzip.compress(s.getvalue().encode(),mtime=0))


def main_tables(rows):
    groups={(n,a):{} for n in ('2','5') for a in ARMS}
    for r in rows:
        g=groups[r['size'],r['arm']]
        require(key(r) not in g and sum(int(r[f]) for f in ('own','foreign','other','open'))==4)
        g[key(r)]=r
    summary=[]
    changes=[]
    for (n,a),g in groups.items():
        ref=groups['2','both']
        require(g.keys()==ref.keys() and all(g[k]['same']==ref[k]['same'] for k in g))
        counts=Counter(r['state'] for r in g.values())
        item=dict(size=n,arm=a,positions=len(g))
        for f in ('own','foreign','other','conflict','partial','open'):
            item['state_'+f]=counts[f]
        require(sum(list(item.values())[3:])==len(g))
        for f in ('own','foreign','other','open','lost','gain'):
            item['links_'+f]=sum(int(r[f]) for r in g.values())
        same=[r for r in g.values() if r['same']=='1']
        item.update(identical=len(same),same_own=sum(r['state']=='own' for r in same))
        summary.append(item)
        for start in ([(n,'both')] if a!='both' else [])+([('2',a)] if n=='5' else []):
            for state in ('own','foreign'):
                before={k for k,r in groups[start].items() if r['state']==state}
                after={k for k,r in g.items() if r['state']==state}
                changes.append(dict(start='_'.join(start),end=n+'_'+a,state=state,
                                    retained=len(before&after),lost=len(before-after),new=len(after-before)))
    return summary,changes


def corner_tables(rows):
    require(len({key(r,CORNER) for r in rows})==len(rows))
    results=[]
    for field in OPTIONS:
        counts=Counter(int(r[field]) for r in rows)
        require(set(counts)<={0,1,2})
        hits=[r for r in rows if r[field]=='2']
        results.append(dict(arm=field,corners=len(rows),none=counts[0],single=counts[1],full=counts[2],
                            positions=len({key(r) for r in hits}),pairs=len({key(r)[:2] for r in hits}),
                            templates=len({r['template'] for r in hits})))
    return results,[r for r in rows if any(r[f]=='2' for f in OPTIONS)]


def run(raw,near,dist,examples,dest):
    raw,near,dist,examples,dest=map(Path,(raw,near,dist,examples,dest))
    dest.mkdir(exist_ok=True,parents=True)
    records,checks,rows=[],[],[]
    for t in range(5):
        for b in range(4):
            stem=f'{t}_{b}'
            for n in (2,5):
                batch=read(raw/f'attempts_{stem}_{n}.csv')
                require(batch and all((r['template'],r['batch'],r['size'])==(str(t),str(b),str(n)) for r in batch))
                records.extend(batch)
                path=raw/f'checks_{stem}_{n}.csv'
                if not b or path.exists():
                    checks.extend(read(path))
            old=read(near/f'corners_{stem}.csv')
            combined=read(dist/f'distance_{stem}.csv')
            require(len(old)==len(combined) and old and
                    all(key(r,CORNER+STATES)==key(s,CORNER+STATES) for r,s in zip(old,combined)))
            rows.extend(combined)
    summary,changes=main_tables(records)
    neighbours,events=corner_tables(rows)
    cases=read(examples/'examples.csv')
    require(Counter(key(r,CORNER) for r in cases)==Counter(key(r,CORNER) for r in rows if r['neither']=='2'))
    for name,data in [('main',summary),('changes',changes),('neighbours',neighbours),
                      ('events',events),('checks',checks),('examples',cases)]:
        save(dest/(name+'.csv'),data)
    for name in ('runs.csv','control.csv'):
        shutil.copyfile(near/name,dest/name)
    for f in examples.glob('case_03_*.png'):
        shutil.copyfile(f,dest/f.name)
    pack(dest/'attempts.csv.gz',records)
    pack(dest/'corners.csv.gz',rows)
    print(len(records),len(rows),len({key(r) for r in rows}),len(checks),
          sum(int(r['verified']) for r in read(near/'runs.csv')))


if __name__=='__main__':
    run(*sys.argv[1:])
