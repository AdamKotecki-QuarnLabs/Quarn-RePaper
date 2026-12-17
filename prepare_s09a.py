"""Anonymous short-end tensors and separate keys for the pilot."""
from edges_s09a import simulation,OUT,parts,Path,save
from ends_s08l2 import describe
import sys
import numpy as np

def prepare(data,names):
    return np.array([describe(a)[0] for k in names for a in (data[k],data[k][::-1,::-1])],dtype='f')

def run(folder,work):
    rng=np.random.default_rng(907)
    work.mkdir(exist_ok=True)
    records=[]
    for seed in [*range(201,213),*range(301,306)]:
        data,edges=simulation(seed,size=(2600,2100) if seed<300 else (3000,2400))
        if seed<300:
            keys=list(data)
            chosen=edges
        else:
            chosen=[];used=set()
            for idx in rng.permutation(len(edges)):
                u,v=edges[idx]
                if u not in used and v not in used:
                    chosen.append((u,v))
                    used.update([u,v])
                    if len(chosen)==27:
                        break
            assert len(chosen)==27 and len(data)>=189,(seed,len(data),len(chosen))
            keys=sorted(used)+rng.choice(sorted(set(data)-used),135,replace=False).tolist()
        rng.shuffle(keys)
        endpoints=prepare(data,keys)
        pairs=np.array([(keys.index(u)*2,keys.index(v)*2+1) for u,v in chosen])
        np.save(work/f'input_{seed}.npy',endpoints)
        np.save(work/f'key_{seed}.npy',pairs)
        records.append(dict(seed=seed,group='train' if seed<300 else 'check',pieces=len(keys),pairs=len(pairs)))
    real=dict(parts(folder))
    assert len(real)==189
    keys=list(real)
    rng.shuffle(keys)
    np.save(work/'input_real.npy',prepare(real,keys))
    (work/'names.txt').write_text('\n'.join(k+a for k in keys for a in ('B','T'))+'\n')
    save('splits.csv',records)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
