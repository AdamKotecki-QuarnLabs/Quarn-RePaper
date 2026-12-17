"""Frozen rules for partial independent evidence from the original."""
import csv, json, sys
from pathlib import Path
from itertools import combinations
from collections import defaultdict
import numpy as np
from match_s08i import H,BANDS,save

FIELDS=('x','y','band','pos','strip','pct','strip_h','ref_width')


def median(a,default=0.):
    return float(np.median(a)) if len(a) else default


def observations(path):
    if not path.exists():
        return []
    with path.open() as f:
        return [{k:int(r[k]) if k in FIELDS else float(r[k]) for k in r
                 if k not in ('doc','group')} for r in csv.DictReader(f)]


def localize(items,n):
    # No strip number, candidate position or image order influences the match.
    bypos=defaultdict(list)
    for r in items:
        if r['score']>=.52 and r['margin']>=.075:
            bypos[r['pos']].append(r)
    slopes=[]; vertical=[]
    for group in bypos.values():
        for a,b in combinations(group,2):
            db=b['band']-a['band']
            if abs(db)>=2:
                slopes.append((b['x']-a['x'])/db)
                vertical.append((b['y']-a['y'])/db)
    dx=median(slopes); dy=median(vertical,H/BANDS)
    y0=median([r['y']-dy*r['band'] for group in bypos.values() for r in group])
    if len(slopes)<5 or abs(dx)>16 or not 85<dy<155:
        return [(None,[]) for _ in range(n)],dx,dy
    result=[]
    for i in range(1,n+1):
        pool=[r for r in bypos[i] if abs(r['y']-r['band']*dy-y0)<=32]
        def x(r):
            return r['x']-dx*(r['band']-3)
        center=median([x(r) for r in pool])
        retained=[r for r in pool if abs(x(r)-center)<=6]
        if len(retained)<2 or 2*len(retained)<=len(pool):
            result.append((None,[]))
        else:
            result.append((median([x(r) for r in retained]),retained))
    return result,dx,dy


def evaluate(page,items):
    order=page['order']
    g,doc=page['group'],page['doc']
    n=len(order)
    locs,dx,dy=localize(items,n)
    out=[]; flips=set()
    for i,j in combinations(range(n),2):
        a,b=locs[i][0],locs[j][0]
        if a is not None and b is not None and a-b>9:
            flips.update((i,j))
    summary=dict(group=g,doc=doc,strips=n,index_ok=int(order==sorted(order)),
                 index_good=sum(a+1==b for a,b in zip(order,order[1:])),
                 located=sum(x is not None for x,_ in locs),inversions=len(flips),
                 consistent=0,conflict=0,unknown=0,skew=round(dx,4),step_y=round(dy,4),
                 overlap_pct=round(100*page['overlap']/page['area'],3))
    for j,(x,good) in enumerate(locs):
        state='end'; ratio=''
        if j+1<n:
            right=locs[j+1][0]
            state='unknown'
            if x is not None and right is not None:
                widths=[page['geometry'][k]['width'] for k in (j,j+1)]
                expected=median(widths)*dy*BANDS/median([r['strip_h'] for r in good+locs[j+1][1]])
                ratio=round((right-x)/expected,4)
                state='consistent' if .55<=ratio<=1.45 else 'conflict'
            summary[state]+=1
        out.append(dict(group=g,doc=doc,position=j+1,strip=order[j],
                        next_index_ok=int(order[j]+1==order[j+1]) if j+1<n else '',
                        x_ref=round(x,3) if x is not None else '',bands=len(good),
                        score=round(median([r['score'] for r in good]),4) if good else '',
                        inversion=int(j in flips),ratio=ratio,next_image=state))
    summary['image']='conflict' if flips or summary['conflict'] else ('partial' if summary['unknown'] else 'consistent')
    return summary,out


def run(frozen,hits,folder,group='all'):
    data=json.loads((Path(frozen)/'frozen.json').read_text())
    folder=Path(folder); folder.mkdir(exist_ok=True,parents=True)
    pages=[]; strips=[]
    for r in data:
        if group not in ('all',r['group']):
            continue
        path=Path(hits)/r['image'].replace('.png','.csv')
        if not path.exists():
            raise ValueError(f'No band file {path}')
        summary,out=evaluate(r,observations(path))
        pages.append(summary); strips.extend(out)
    save(folder/'pages.csv',pages); save(folder/'strips.csv',strips)
    for g in sorted({p['group'] for p in pages}):
        rows=[p for p in pages if p['group']==g]
        print(g,{k:sum(r[k] for r in rows) for k in list(rows[0])[2:10]})
        for state in ['consistent','conflict','partial']:
            rs=[r['doc'] for r in rows if r['image']==state]
            print(state,len(rs),rs if len(rs)<26 else '')


if __name__=='__main__':
    run(*sys.argv[1:])
