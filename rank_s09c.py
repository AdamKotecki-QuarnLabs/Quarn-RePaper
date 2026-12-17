"""Generate scores in a separate pass, without the D3 key."""
from profiles_s09c import np,sys,Path,OUT,SHIFTS,CENTERS,window,hashlib
from model_s09b import net,SEEDS,features,torch

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

@torch.no_grad()
def rank(work,old):
    models=[]
    with np.load(OUT.parent/'S09b/weights.npz') as data:
        for seed in SEEDS:
            model=net().eval()
            model.load_state_dict({k:torch.from_numpy(data[f'{seed}_both_{k}']) for k in model.state_dict()})
            models.append(model)
    with np.load(work/'strips.npz') as raw,np.load(old/'D3.npz') as check:
        a,b,n=(raw[k] for k in ('left','right','counts'))
        assert np.array_equal(n,check['counts'])
        for src,key in [(a,'a'),(b,'b')]:
            np.testing.assert_array_equal(window(src,0),check[key])
    off=np.r_[0,n.cumsum()[:-1]]
    scores=np.full((len(CENTERS),len(SHIFTS),len(b)),np.nan,'f')
    for j,c in enumerate(CENTERS):
        l=np.repeat(window(a,c),n,axis=0)
        for k,d in enumerate(SHIFTS):
            r=window(b,c+d)
            ok=np.isfinite(l).all((1,2))&np.isfinite(r).all((1,2))
            ok=np.repeat(np.logical_and.reduceat(ok,off),n)
            x=features(l[ok],r[ok])
            s=torch.stack([torch.cat([m(t).flatten() for t in x.split(768)]) for m in models]).mean(0)
            scores[j,k,ok]=s.numpy()
        print(c,np.isfinite(scores[j,:,off]).all(1).sum(),flush=True)
    with np.load(old/'predictions.npz') as chk:
        central=np.mean([chk[f'clean_both_{seed}'] for seed in SEEDS],axis=0)
        np.testing.assert_allclose(scores[0,2],central,atol=2.e-5)
    path=work/'scores.npz'
    np.savez_compressed(path,scores=scores,counts=n)
    (OUT/'scores.sha256').write_text(digest(path)+'\n')

if __name__=='__main__':
    rank(*map(Path,sys.argv[1:]))
