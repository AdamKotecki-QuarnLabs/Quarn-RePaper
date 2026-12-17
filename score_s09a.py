"""Look up the rank of the reference candidate only after all matrices have been saved."""
from pathlib import Path
import numpy as np
from edges_s09a import OUT,read,save
import hashlib,json,sys
NAMES=('shape','plain','jitter')

def evaluate(work):
    rows=[]
    ref=read(OUT.parent/'S08l2/pairs.csv')
    hashes=json.loads((OUT/'scores.sha256.json').read_text())
    for seed in [301,302,303,304,305,'real']:
        f=work/f'scores_{seed}.npy'
        assert hashlib.sha256(f.read_bytes()).hexdigest()==hashes[str(seed)]
        s=np.load(f)
        assert s.shape==(3,378,378) and np.all(np.isfinite(s).sum(2)==376)
        if seed=='real':
            names=(work/'names.txt').read_text().splitlines()
            pairs=[(names.index(x['upper']),names.index(x['lower'])) for x in ref]
        else:
            names=[str(j) for j in range(378)]
            pairs=np.load(work/f'key_{seed}.npy')
            assert len(np.unique(pairs//2))==54
        assert len(pairs)==27
        for num,(a,b) in enumerate(pairs):
            for way,(i,j) in enumerate(((a,b),(b,a))):
                row=dict(seed=seed,pair=num,direction=way,query=names[i],partner=names[j],rms=round(float(s[0,i,j]),5))
                for k,mode in enumerate(NAMES):
                    # Pessimistic tie handling.
                    row[mode]=int((s[k,i]<=s[k,i,j]).sum())
                    row[mode+'_first']=names[np.argmin(s[k,i])]
                if seed=='real':
                    assert row['shape']==int(ref[num]['shape_up' if way else 'shape_down'])
                rows.append(row)
    result=[]
    for group in ['sim','real',301,302,303,304,305]:
        sub=[r for r in rows if (r['seed']!='real' if group=='sim' else r['seed']==group)]
        for mode in NAMES:
            ranks=np.array([r[mode] for r in sub])
            result.append(dict(group=group,method=mode,queries=len(sub),first=int(sum(ranks==1)),
                               top5=int(sum(ranks<=5)),top10=int(sum(ranks<=10)),median=float(np.median(ranks)),
                               both10=int(sum(ranks.reshape(-1,2).max(1)<=10)),
                               shape_cost_px=round(float(np.median([r['rms'] for r in sub])),4)))
    save('ranks.csv',rows)
    save('transfer.csv',result)
if __name__=='__main__':
    evaluate(Path(sys.argv[1]))
