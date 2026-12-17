"""Reindex fixed measurements and reverse local frames before normalizing the scores."""
from rank_s09i import OUT, np, sys, Path, ranking, write
from replay_s09h import short_slots, rows, reserve, read

def inverse(r,p,f):
    a,b=r['src']-1,r['dst']-1
    return dict(r,src=int(p[a]+1),dst=int(p[b]+1),turn=int(r['turn']^f[a]^f[b]),
                side='RL'['RL'.index(r['side'])^f[a]])

def record(r):
    return int(r['src']),int(r['dst']),r['side'],int(r['turn']),r['lag'] if r['lag']=='' else int(r['lag']),int(r['side_rank']),int(r['rank'])

def run(prev,work):
    with np.load(prev/'peaks.npz') as z:y,s=z['y'][:,:,0],z['s'][:,:,0]
    with np.load(work/'features.npz') as z:v=s+.30*z['direction']+.42*z['contour']
    expected=set(map(record,read(work/'joint.csv')))
    results=[]
    for seed in range(901,911):
        rng=np.random.default_rng(seed)
        p=rng.permutation(189);f=rng.integers(2,size=189)
        idx=(2*p[:,None]+(f[:,None]^np.arange(2))).ravel()
        ix=np.ix_(idx,idx)
        x=ranking(v[ix])
        opts=rows(x,y[ix],np.full_like(x,-np.inf))
        restored=reserve(short_slots(),[inverse(r,p,f) for r in opts])
        got=set(map(record,restored))
        results.append(dict(seed=seed,flipped=int(f.sum()),listed=len(got),identical=len(expected&got),
           picked=sum(bool(r[-1]) for r in got),matched=sum(bool(r[-1]) for r in got&expected)))
    write(OUT/'shuffle.csv',results)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
