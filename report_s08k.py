"""Audit the fixed choices against indices, local reference matches and entire scans."""
import csv,gzip,json,sys
from collections import defaultdict
from pathlib import Path
from rows_s08k import rotated,MODES
from freeze_s08i import ROOT
from assess_s08i import evaluate,FIELDS
from match_s08i import save

OUT=ROOT/'S08k'
METHODS=('base',*MODES,'consensus')


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def proposals(r):
    shifts={m:r['choices'][m]['shift'] for m in MODES}
    # Additional exploratory comparison defined AFTER looking at the primary results.
    vote=shifts['main'] if shifts['main']==shifts['line']==shifts['narrow'] else 0
    return dict(base=0,**shifts,consensus=vote)


def tables(data):
    old=json.loads(gzip.decompress((ROOT/'S08i/frozen.json.gz').read_bytes()))
    bands=defaultdict(list)
    with gzip.open(ROOT/'S08i/bands.csv.gz','rt') as f:
        for b in csv.DictReader(f):
            bands[b['group'],b['doc']].append({k:int(b[k]) if k in FIELDS else float(b[k])
                                              for k in b if k not in ('group','doc')})
    whole={(r['group'],r['doc'],int(r['shift'])):r for r in load(OUT/'whole.csv')}
    pages=[]; ranks=[]
    for r,o,b,w in zip(data,old,load(ROOT/'S08i/pages.csv'),load(ROOT/'S08i/whole.csv'),strict=True):
        g,d,order=r['group'],r['doc'],r['order']
        n=len(order)
        start=order.index(1)
        need=start if rotated(order,start)==list(range(1,n+1)) else -1
        base=whole[g,d,0]
        if any(base[k]!=w[k] for k in w) or o['order']!=order:
            raise ValueError(('S08i differs',g,d))
        if need>0:
            s=[j['main'] for j in r['joints']]
            ranks.append(dict(group=g,doc=d,needed=need,rank=1+sum(x<s[need] for x in s),
                              ties=s.count(s[need]),target=round(s[need],5),
                              **{k:round(v,5) for k,v in r['choices']['main'].items()}))
        for mode,k in proposals(r).items():
            im=r['images'][str(k)]
            y=whole[g,d,k]
            if im['sha256']!=y['sha256']:
                raise ValueError('Mismatched mosaic')
            p=dict(o,**im)
            p.update(order=rotated(order,k),geometry=rotated(o['geometry'],k))
            items=[dict(t,pos=(t['pos']-1-k)%n+1) for t in bands[g,d]]
            stats,_=evaluate(p,items)
            if mode=='base' and any(str(stats[x])!=b[x] for x in b):
                raise ValueError(('Local matches differ',b,stats))
            def delta(x):
                return round(float(y[x])-float(base[x]),2) if y[x] and base[x] else ''
            pages.append(dict(method=mode,**stats,needed=need,shift=k,first=p['order'][0],
                              registered=y['registered'],ref_pct=y['ref_pct'],rec_pct=y['rec_pct'],
                              delta_ref=delta('ref_pct'),delta_rec=delta('rec_pct'),file=y['image']))
    summary=[]
    for m in METHODS:
        rows=[p for p in pages if p['method']==m]
        summary.append(dict(method=m,changed=sum(p['shift']!=0 for p in rows),
                            fixed=sum(p['needed']>0 and p['index_ok'] for p in rows),
                            lost=sum(p['needed']==0 and not p['index_ok'] for p in rows),
                            other_changed=sum(p['needed']==-1 and p['shift']!=0 for p in rows),
                            **{k:sum(p[k] for p in rows) for k in
                               ['index_ok','index_good','consistent','conflict','unknown']},
                            **{'pages_'+k:sum(p['image']==k for p in rows)
                               for k in ['consistent','conflict','partial']},
                            registered=sum(int(p['registered']) for p in rows)))
    return pages,summary,ranks


def run(folder):
    raw=(Path(folder)/'locked.json').read_bytes()
    pages,summary,ranks=tables(json.loads(raw))
    (OUT/'locked.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    save(OUT/'pages.csv',pages)
    save(OUT/'changes.csv',[p for p in pages if p['shift']])
    save(OUT/'summary.csv',summary)
    save(OUT/'rank.csv',ranks)


if __name__=='__main__':
    run(sys.argv[1])
