"""Reassemble S08i and freeze all possible proposals before evaluating."""
import json,sys,zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import cv2 as cv
from freeze_s08i import readstrip,verify,mosaic,SEED,digest
from rows_s08k import rotated,scan


def jobs(archive,out):
    with zipfile.ZipFile(archive) as z:
        names=sorted(z.namelist())
        for g,n,total in [('D2',20,507),('D3',100,2292)]:
            rng=np.random.default_rng(SEED)
            pages={}
            for name in names:
                if name.startswith(f'datasets/{g}/mechanical/') and '/strips/' in name and name.endswith(('.jpg','.jpeg')):
                    pages.setdefault(name.split('/')[3],[]).append(name)
            if n!=len(pages) or total!=sum(map(len,pages.values())):
                raise ValueError('Incomplete mechanical scans')
            for doc,keys in pages.items():
                yield archive,out,g,doc,keys,rng.permutation(len(keys))


def render(folder,g,doc,samples,order,k):
    image,geometry,overlap,area=mosaic([samples[j] for j in rotated(order,k)])
    name=f'{g}_{doc}_{k:02}.png'
    if not cv.imwrite(str(folder/name),image,[cv.IMWRITE_PNG_COMPRESSION,2]):
        raise IOError(name)
    return dict(image=name,sha256=digest(folder/name),overlap=overlap,area=area)


def process(job):
    archive,out,g,doc,keys,perm=job
    with zipfile.ZipFile(archive) as z:
        samples=[readstrip(z,keys[i]) for i in perm]
    order,joints,choices=scan(samples)
    images={str(k):render(out,g,doc,samples,order,k)
            for k in sorted({0}|{p['shift'] for p in choices.values()})}
    return dict(group=g,doc=doc,order=[int(perm[i])+1 for i in order],
                joints=joints,choices=choices,images=images)


def run(archive,out,workers=5):
    verify(archive)
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(workers)) as pool:
        rows=list(pool.map(process,list(jobs(archive,out))))
    f=out/'locked.json'
    f.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
    print(digest(f),len(rows),sum(len(r['images']) for r in rows),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:])
