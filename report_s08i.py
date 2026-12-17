"""Reconcile reference evidence, the source index and the frozen input."""
from collections import Counter
import csv,gzip,io,json,sys
from pathlib import Path
from freeze_s08i import ROOT,digest
from match_s08i import save


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def pack(path,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    path.write_bytes(gzip.compress(s.getvalue().encode(),mtime=0))


def summary(rows,links):
    total={k:sum(int(r[k]) for r in rows) for k in ('strips','index_ok','index_good','located',
                                                    'consistent','conflict','unknown')}
    total['pages']=len(rows)
    total['by_page']=dict(sorted(Counter((r['index_ok']+'_'+r['image']) for r in rows).items()))
    total['by_link']=dict(sorted(Counter((r['next_index_ok']+'_'+r['next_image']) for r in links
                                         if r['next_image']!='end').items()))
    total['overlap_mean_pct']=round(sum(float(r['overlap_pct']) for r in rows)/len(rows),3)
    return total


def run(frozen,hits,folder):
    frozen,hits,folder=map(Path,(frozen,hits,folder))
    data=json.loads((frozen/'frozen.json').read_text())
    pages=load(folder/'pages.csv'); strips=load(folder/'strips.csv')
    if len(pages)!=120 or len(strips)!=2799:
        raise ValueError('Corpus size')
    reports={}; bands=[]; manifests=[]
    for page,r in zip(pages,data,strict=True):
        g,doc=r['group'],r['doc']
        sr=[s for s in strips if (s['group'],s['doc'])==(g,doc)]
        if (page['group'],page['doc'])!=(g,doc) or [int(s['strip']) for s in sr]!=r['order']:
            raise ValueError(doc)
        img=frozen/r['image']
        if digest(img)!=r['sha256']:
            raise ValueError('Image mismatch')
        manifests.append({k:r[k] for k in ('group','doc','image','sha256','overlap','area')})
        bands.extend(load(hits/(img.stem+'.csv')))
        stats=json.loads((ROOT/'S02'/f'{g}.json').read_text())['pages'][doc]
        if stats['combined']!=int(page['index_good']) or stats['n']!=len(sr):
            raise ValueError('S02 mismatch')
        for category in ('consistent','conflict','unknown'):
            if sum(s['next_image']==category for s in sr)!=int(page[category]):
                raise ValueError('Bad counts')
    save(folder/'hashes.csv',manifests)
    pack(folder/'bands.csv.gz',bands)
    (folder/'frozen.json.gz').write_bytes(gzip.compress((frozen/'frozen.json').read_bytes(),mtime=0))
    for g in ['D2','D3','all']:
        reports[g]=summary([r for r in pages if g in (r['group'],'all')],
                           [r for r in strips if g in (r['group'],'all')])
    (folder/'results.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports,indent=2))


if __name__=='__main__':
    run(*sys.argv[1:])
