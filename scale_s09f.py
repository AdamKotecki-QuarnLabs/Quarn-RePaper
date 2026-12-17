"""Measure reference scale by line spacing. No predictions enter strip registration."""
from register_s09f import corr,locate,links,cv,np,strips,OUT,read,write,Path,hashlib,sys

def pitch(group):
    c=np.sum([np.correlate(m[:,6:-6].mean(1),m[:,6:-6].mean(1),'full')[len(m)-1:][:50] for m in group],0)
    i=np.argmax(c[22:36])+22
    return i+.5*(c[i-1]-c[i+1])/(c[i-1]-2*c[i]+c[i+1])

def run(folder):
    data=strips(folder/'test.png')
    base=1-cv.imread(str(folder/'ref.png'),0)/255.
    ratio=pitch(data)/pitch([base])
    print('scale',pitch(data),pitch([base]),ratio)
    ref=cv.GaussianBlur(cv.resize(base.astype('f'),None,fx=ratio,fy=ratio,interpolation=cv.INTER_CUBIC),(5,5),.85)
    positions=[];all_votes=[]
    for i,im in enumerate(data,1):
        votes=corr(ref,im,i,0)+corr(ref,im[::-1,::-1],i,1)
        all_votes.extend(votes)
        both=[locate(votes,f) for f in (0,1)]
        flip=int(both[1][0]>both[0][0])
        n,x,y=both[flip];other=both[1-flip][0]
        strong=[r['row']+55 for r in votes if r['flip']==flip and r['score']>=.6 and abs(r['x']-x)<=5 and abs(r['dy']-y)<=24]
        ok=n>=3 and n-other>=2
        positions.append(dict(src=i,flip=flip,x=x,dy=y,n=n,other=other,ok=int(ok),strong=len(strong),
            strict=int(ok and len(strong)>=4 and min(strong)<len(im)/2<max(strong))))
    write(OUT/'scaled_votes.csv',all_votes)
    write(OUT/'scaled_positions.csv',positions)
    for line in (OUT/'strip_frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h
    pred={(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):r for r in read(OUT/'strips.csv')}
    seq=[]
    for a,b in links(positions):
        for i,j,back in ((a,b,0),(b,a,1)):
            side='RL'[i['flip']^back];turn=i['flip']^j['flip']
            r=pred.get((i['src'],j['src'],side,turn),{})
            seq.append(dict(left=a['src'],right=b['src'],src=i['src'],dst=j['src'],side=side,turn=turn,
                    strict=int(a['strict'] and b['strict']),rank=int(r.get('rank',0)),side_rank=int(r.get('side_rank',0))))
    if seq:write(OUT/'scaled_pairs.csv',seq)
    for k in ('ok','strict'):
        q=[r for r in seq if k=='ok' or r['strict']]
        print(k,sum(r[k] for r in positions),len(q),sum(r['rank']==1 for r in q),sum(r['rank']>0 for r in q),sum(r['side_rank']>0 for r in q))
if __name__=='__main__':run(Path(sys.argv[1]))
