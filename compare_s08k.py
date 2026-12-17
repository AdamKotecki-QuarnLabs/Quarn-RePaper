"""Measure registered, locked mosaics against their intact physical references."""
import json,gzip,sys,zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from freeze_s08i import ROOT,index,verify,digest
from whole_s08i import compare,save


def frozen(folder):
    old=json.loads(gzip.decompress((ROOT/'S08i/frozen.json.gz').read_bytes()))
    data=json.loads((folder/'locked.json').read_text())
    if len(data)!=120:
        raise ValueError('Missing pages')
    for r,o in zip(data,old,strict=True):
        if any(o[k]!=r[k] for k in ('group','doc','order')) or r['images']['0']['sha256']!=o['sha256']:
            raise ValueError(('S08i order or image changed',r['group'],r['doc']))
        for v in r['images'].values():
            if digest(folder/v['image'])!=v['sha256']:
                raise ValueError('Modified image')
    return data


def run(archive,folder,dest,workers=6):
    folder=Path(folder);verify(archive)
    rows=frozen(folder)
    jobs=[]; shifts=[]
    with zipfile.ZipFile(archive) as z:
        lookup={(g,doc):ref for g in ('D2','D3') for doc,keys,ref in index(z,g)}
    for r in rows:
        g,d=r['group'],r['doc']
        for k,img in sorted(r['images'].items(),key=lambda p:int(p[0])):
            jobs.append((archive,folder,dict(group=g,doc=d,**img),lookup[g,d]))
            shifts.append(dict(shift=int(k),**img))
    print(len(jobs),'images',flush=True)
    with ProcessPoolExecutor(int(workers)) as pool:
        results=[dict(**s,**p) for s,p in zip(shifts,pool.map(compare,jobs),strict=True)]
    save(Path(dest)/'whole.csv',results)
    print(sum(r['registered'] for r in results),'registered')


if __name__=='__main__':
    run(*sys.argv[1:])
