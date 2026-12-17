"""Post-hoc sensitivity to tie-breaking in the S02 chain. No new documents."""
import gzip,json,sys,zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from run_s02 import profiles,scores,chain
from freeze_s08k import jobs,readstrip,verify
from report_s08k import OUT,save


def trial(pair):
    (archive,_,g,d,keys,perm),locked=pair
    with zipfile.ZipFile(archive) as z:
        a=scores([profiles(*readstrip(z,keys[i])) for i in perm])['combined']
    o=perm[chain(a)]+1
    if o.tolist()!=locked['order'] or (g,d)!=(locked['group'],locked['doc']):
        raise ValueError('Different starting order')
    rng=np.random.default_rng(20261217)
    same=0
    for _ in range(100):
        p=rng.permutation(len(perm))
        out=perm[p[chain(a[np.ix_(p,p)])]]+1
        same+=int(np.array_equal(o,out))
    return dict(group=g,doc=d,permutations=100,unchanged=same)


def run(archive,workers=6):
    verify(archive)
    locked=json.loads(gzip.decompress((OUT/'locked.json.gz').read_bytes()))
    with ProcessPoolExecutor(int(workers)) as pool:
        rows=list(pool.map(trial,zip(jobs(archive,None),locked,strict=True)))
    save(OUT/'shuffle.csv',rows)
    print(sum(r['unchanged'] for r in rows),[r for r in rows if r['unchanged']!=100])


if __name__=='__main__':
    run(*sys.argv[1:])
