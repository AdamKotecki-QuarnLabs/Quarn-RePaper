"""Exploratory list of five from four faces on physical paper, using S08l.2 features."""
from pathlib import Path
from unittest.mock import patch
from collections import defaultdict, Counter
import csv,sys,json
import numpy as np
from ends_s08l2 import parts,costs
import sides_s08l2
from score_s09c4 import OUT,table,sha,savecsv

def rank(folder,work):
    data=list(parts(folder))
    rng=np.random.default_rng(611)
    perm=rng.permutation(len(data))
    objs=[(f'{j:03}',data[i][1][::-1,::-1] if rng.integers(2) else data[i][1]) for j,i in enumerate(perm,1)]
    with patch.object(sides_s08l2,'parts',lambda p:iter(objs)),patch.object(sides_s08l2,'OUT',work):
        sides_s08l2.run(folder)
    S=np.load(work/'sides.npz')['score'].astype(float)
    names,_,C,*_=costs(objs)
    assert len(names)==378
    mats=[]
    for scores in [S,-C]:
        n=len(scores)
        ok=np.arange(n)[:,None]//2!=np.arange(n)[None,:]//2
        if not mats:ok &= scores>-10  # sentinel for invalid or too short sides
        scores=np.where(ok,scores,np.nan)
        def weights(arr):
            good=np.isfinite(arr).any(1)
            result=np.full_like(arr,np.nan)
            a=arr[good]
            result[good]=(a-np.nanmean(a,axis=1,keepdims=True))/np.maximum(np.nanstd(a,axis=1,keepdims=True),1e-6)
            return result
        mats.append((weights(scores)+weights(scores.T).T)/2)
    rows=[]
    for i in range(len(objs)):
        options=[]
        for s,m in zip(('RL','BT'),mats):
            for f,side in enumerate(s):
                seen=set()
                for j in np.argsort(-m[2*i+f]):
                    if not np.isfinite(m[2*i+f,j]):break
                    if j//2==i or j//2 in seen:continue
                    seen.add(j//2)
                    rot=int(f^(j%2)^(side in 'BT'))
                    options.append((float(m[2*i+f,j]),int(j//2+1),side,rot,len(seen)))
                    if len(seen)==5:break
        used=set()
        for v,j,s,r,sr in sorted(options,reverse=True):
            rank=0
            if j not in used:
                used.add(j)
                if len(used)<=5:rank=len(used)
            rows.append(dict(id=i+1,candidate=j,side=s,turn=r,score=round(v,5),rank=rank,side_rank=sr))
    savecsv(work/'paper.csv',rows)
    print(sha(work/'paper.csv'))
def balanced(work):
    rows=table(work/'paper.csv')
    groups=defaultdict(list)
    for r in rows:groups[int(r['id'])].append(r)
    for group in groups.values():
        used=set()
        for r in sorted(group,key=lambda q:int(q['side_rank'])):
            r['rank']=0
            if len(used)<5 and r['candidate'] not in used:
                used.add(r['candidate']);r['rank']=len(used)
    savecsv(work/'balanced.csv',rows)
    assess(work,'balanced')
def assess(work,name='paper'):
    from score_s09c2 import physical
    signs,targets,_=physical(table(OUT/'../S09c2/a_key.csv'))
    data=table(work/(name+'.csv'))
    scores={'sha256':sha(work/(name+'.csv'))}
    for kind in ['XY','X','Y']:
        ref=set()
        for d,a,b in targets:
            if d not in kind:continue
            for i,j,back in ((a,b,0),(b,a,1)):
                side=('RL' if d=='X' else 'BT')[signs[i]^back]
                ref.add((i,j,side,signs[i]^signs[j]))
        res={'directed':len(ref)}
        for q in ['rank','side_rank']:
            for n in (1,5):
                matches={(int(r['id']),int(r['candidate']),r['side'],int(r['turn'])) for r in data if 0<int(r[q])<=n}
                res[q+str(n)]=len(ref&matches)
                if q=='rank' and n==5:
                    res['pieces_with_ref']=len(set(i for i,j,s,r in ref))
                    res['pieces_with_hit']=len(set(i for i,j,s,r in ref&matches))
                    res['once']=len(set(tuple(sorted((i,j))) for i,j,s,r in ref&matches))
        scores[kind]=res
    print(scores)
    (OUT/(name+'.json')).write_text(json.dumps(scores,indent=2)+'\n')
if __name__=='__main__':globals()[sys.argv[1]](*map(Path,sys.argv[2:]))
