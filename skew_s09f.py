"""Correct interior votes for a common shear in the printed reference."""
from scale_s09f import pitch,links,cv,np,strips,OUT,read,write,Path,hashlib,sys

def consensus(votes):
    clusters=[[v for v in votes if abs(v['adjusted']-q['adjusted'])<=5 and abs(v['dy']-q['dy'])<=24] for q in votes]
    return max(clusters,key=lambda c:(len(c),sum(r['score'] for r in c)),default=[])

def run(folder):
    data=strips(folder/'test.png')
    base=1-cv.imread(str(folder/'ref.png'),0)/255.
    ratio=pitch(data)/pitch([base])
    ref=cv.resize(base.astype('f'),None,fx=ratio,fy=ratio,interpolation=cv.INTER_CUBIC)
    votes=[]
    for r in read(OUT/'scaled_votes.csv'):
        r={k:int(v) if k!='score' else float(v) for k,v in r.items()}
        y=r['row']+r['dy'];x=r['x']
        if r['score']>=.6 and ref[y:y+110,x-11:x+12].sum()>=25:
            r['ref_y']=y+55;votes.append(r)
    slopes=[(b['x']-a['x'])/(b['ref_y']-a['ref_y']) for a in votes for b in votes if
        a['src']==b['src'] and a['flip']==b['flip'] and b['row']-a['row']>=360 and abs(a['dy']-b['dy'])<=12]
    shear=float(np.median(slopes));print('shear',shear,len(slopes))
    for r in votes:r['adjusted']=r['x']-shear*(r['ref_y']-600)
    positions=[]
    for i,im in enumerate(data,1):
        choices=[consensus([r for r in votes if r['src']==i and r['flip']==f]) for f in (0,1)]
        f=int(len(choices[1])>len(choices[0]));q=choices[f];other=len(choices[1-f])
        def med(a):return round(float(np.median(a)),2) if a else None
        upper=med([r['adjusted'] for r in q if r['row']+55<len(im)/2])
        lower=med([r['adjusted'] for r in q if r['row']+55>len(im)/2])
        ok=len(q)>=4 and len(q)-other>=2 and upper!=None and lower!=None
        positions.append(dict(src=i,flip=f,x=med([r['adjusted'] for r in q]),dy=med([r['dy'] for r in q]),
                             n=len(q),other=other,upper=upper,lower=lower,ok=int(ok)))
    write(OUT/'skew_positions.csv',positions)
    for line in (OUT/'strip_frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h
    pred={(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):r for r in read(OUT/'strips.csv')}
    seq=[]
    for a,b in links(positions):
        assert a['upper']<b['upper'] and a['lower']<b['lower']
        for i,j,back in ((a,b,0),(b,a,1)):
            side='RL'[i['flip']^back];turn=i['flip']^j['flip']
            r=pred.get((i['src'],j['src'],side,turn),{})
            seq.append(dict(left=a['src'],right=b['src'],src=i['src'],dst=j['src'],side=side,turn=turn,
                    rank=int(r.get('rank',0)),side_rank=int(r.get('side_rank',0))))
    if seq:write(OUT/'skew_pairs.csv',seq)
    print(sum(r['ok'] for r in positions),len(seq),sum(r['rank']==1 for r in seq),sum(r['rank']>0 for r in seq),sum(r['side_rank']>0 for r in seq))
if __name__=='__main__':run(Path(sys.argv[1]))
