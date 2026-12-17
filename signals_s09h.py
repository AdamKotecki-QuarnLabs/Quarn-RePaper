"""Diagnostic only. Rescore fixed positions for ALL candidates before lookup."""
from replay_s09h import OUT, np, sys, Path, images, long_edge, lists, ranking, write, read

def signals(imgs,y,s):
    left,right=[np.stack([long_edge(im,r)[[0,1,2,3,8]] for im in imgs]) for r in (False,True)]
    result=np.zeros((3,*s.shape))
    ii,jj=np.nonzero(np.isfinite(s))
    for k in range(0,len(ii),512):
        i,j=ii[k:k+512],jj[k:k+512]
        row=np.arange(512)[None,:]-y[i,j,None]
        a=right[i].astype(float)
        b=left[j[:,None],:,row.clip(0,511)].transpose(0,2,1).astype(float)
        mask=(row>=0)&(row<512)&(a[:,4]>0)&(b[:,4]>0)
        dot=(a[:,:4]*b[:,:4]*mask[:,None]).sum(2)*2
        energy=((a[:,:4]**2+b[:,:4]**2)*mask[:,None]).sum(2)
        sim=dot/(energy+[3,3,1,18])
        sim[:,:2]-=.27*(energy[:,:2]-dot[:,:2])/(energy[:,:2]+4)
        result[:,i,j]=sim[:,0]+.28*sim[:,1],.34*sim[:,2],.16*sim[:,3]
    assert np.abs(result.sum(0)[ii,jj]-s[ii,jj]).max()<.0001
    return result

def run(folder,work):
    with np.load(work/'peaks.npz') as z:y,s,x=z['y'][:,:,0],z['s'][:,:,0],z['x']
    ink,line,shape=signals(images(folder),y,s)
    valid=np.isfinite(x)
    scores={'base':x,'oneway':s}
    for key,component in [('ink',ink),('line',line),('shape',shape)]:
        scores[key]=ranking(np.where(valid,component,-np.inf))
        scores['without_'+key]=ranking(np.where(valid,s-component,-np.inf))
    pred={}
    for name,v in scores.items():
        pred[name]={(r['src'],r['dst'],r['side'],r['turn']):r['rank'] for r in lists(v,y) if r['side'] in 'LR'}
    results=[]
    for r in read(OUT/'directions.csv'):
        key=int(r['src']),int(r['dst']),r['side'],int(r['turn'])
        one=dict(src=key[0],dst=key[1],side=key[2],turn=key[3],ink_group=r['ink'],aligned=int(r['nearest_peak']=='1'))
        one.update({k:v.get(key,-1) for k,v in pred.items()})
        assert one['base']==(int(r['rank']) if int(r['side_rank']) else -1)
        results.append(one)
    write(OUT/'changes.csv',results)
    rows=[]
    for name in pred:
        data=[r for r in results if r['aligned']]
        hits=[r for r in data if r[name]>0]
        rows.append(dict(mode=name,side=sum(r[name]>=0 for r in data),hit=len(hits),
              pairs=len({tuple(sorted([r['src'],r['dst']])) for r in hits}),
              gain=sum(r['base']<=0 for r in hits),loss=sum(r[name]<=0 and r['base']>0 for r in data),
              both=sum(r['ink_group']=='both' for r in hits),none=sum(r['ink_group']=='none' for r in hits)))
    write(OUT/'signals.csv',rows)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
