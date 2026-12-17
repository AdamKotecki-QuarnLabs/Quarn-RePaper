"""Exploratory oracle-position check. No position search and no visual agent."""
from trial_s09c3 import *
from eval_s09c3 import read
from shred_s09 import contacts
from collections import Counter,defaultdict

def slots(pdf):
    imgs=np.stack(list(pages(pdf)))
    m=maskmap(imgs[0].shape)
    rows=read('key.csv')
    lut={(int(r['doc'][1:])-1,int(r['piece'])):int(r['label']) for r in rows}
    pairs=defaultdict(Counter)
    for d,a,b,n in contacts(m):
        pairs[min(a,b),max(a,b)][d,a,b]+=n
    y,x=np.where(m[:,1:]!=m[:,:-1])
    ids=m[y,x]*1000+m[y,x+1]
    result=[]
    for p in pairs.values():
        sizes={d:sum(v for k,v in p.items() if k[0]==d) for d in 'xy'}
        if sizes['y']>sizes['x']:continue
        (_,a,b),length=max(((k,v) for k,v in p.items() if k[0]=='x'),key=lambda t:t[1])
        if length<8:continue
        side=np.where(ids==a*1000+b)[0]
        assert len(side)==length
        left=imgs[:,y[side],x[side]].astype(int)
        right=imgs[:,y[side],x[side]+1].astype(int)
        options=np.array([i for i in range(10) if (i,b) in lut])
        for i in range(10):
            if (i,a) not in lut or (i,b) not in lut:continue
            costs=np.abs(right[options]-left[i]).sum(axis=1)
            truth=costs[options==i][0]
            best=(costs==costs.min()).sum()
            result.append(dict(left=lut[i,a],right=lut[i,b],choices=len(options),dark=int((left[i]<150).sum()),unique=int(best==1),
                   hit=int(truth==costs.min() and best==1),top5=int((costs<=truth).sum()<=5)))
    assert len(result)==7553
    def totals(arr):
        return dict(total=len(arr),**{k:sum(r[k] for r in arr) for k in ('unique','hit','top5')})
    return dict(all=totals(result),ink=totals([r for r in result if r['dark']>=5]),faint=totals([r for r in result if r['dark']<5]))
if __name__=='__main__':
    data=slots(Path(sys.argv[1]))
    (OUT/'slots.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
