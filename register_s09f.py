"""Estimate positions from the interiors of the physical strips, separately from edge scores."""
import cv2 as cv
import numpy as np
from pathlib import Path
import sys,hashlib
from strip_s09f import strips,OUT,write
from edges_s09a import read
cv.setNumThreads(1)
def corr(ref,im,k,flip):
    votes=[]
    for y in range(160,1481,120):
        p=im[y:y+110,9:32]
        if p.sum()<50:continue
        score=cv.matchTemplate(ref,cv.GaussianBlur(p,(5,5),.85),cv.TM_CCOEFF_NORMED)
        _,v,_,(x,yy)=cv.minMaxLoc(score)
        votes.append(dict(src=k,flip=flip,row=y,x=x+11,dy=yy-y,score=round(v,5)))
    return votes

def locate(votes,flip):
    hits=[r for r in votes if r['score']>=.48 and r['flip']==flip]
    clusters=[[v for v in hits if abs(v['x']-q['x'])<=5 and abs(v['dy']-q['dy'])<=24] for q in hits]
    best=max(clusters,key=lambda c:(len(c),sum(r['score'] for r in c)),default=[])
    if not best:return 0,0,0
    return len(best),float(np.median([r['x'] for r in best])),float(np.median([r['dy'] for r in best]))

def links(positions):
    valid=sorted([r for r in positions if r['ok']],key=lambda r:r['x'])
    for a,b in zip(valid,valid[1:]):
        if not 28<=b['x']-a['x']<=46:continue
        if sum(28<=q['x']-a['x']<=46 for q in valid)!=1 or sum(28<=b['x']-q['x']<=46 for q in valid)!=1:continue
        yield a,b

def main(folder):
    for line in (OUT/'strip_frozen.sha256').read_text().splitlines():
        h,f=line.split();assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h
    data=strips(folder/'test.png')
    ref=cv.GaussianBlur(1-cv.imread(str(folder/'ref.png'),0).astype('f')/255,(5,5),.85)
    positions=[];all_votes=[]
    for i,im in enumerate(data,1):
        votes=corr(ref,im,i,0)+corr(ref,im[::-1,::-1],i,1)
        all_votes.extend(votes)
        both=[locate(votes,f) for f in (0,1)]
        flip=int(both[1][0]>both[0][0])
        n,x,y=both[flip];other=both[1-flip][0]
        positions.append(dict(src=i,flip=flip,x=x,dy=y,n=n,other=other,ok=int(n>=3 and n-other>=2)))
    write(OUT/'votes.csv',all_votes)
    write(OUT/'positions.csv',positions)
    pred={(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):r for r in read(OUT/'strips.csv')}
    seq=[]
    for a,b in links(positions):
        for i,j,back in ((a,b,0),(b,a,1)):
            side='RL'[i['flip']^back];turn=i['flip']^j['flip']
            r=pred.get((i['src'],j['src'],side,turn),{})
            seq.append(dict(left=a['src'],right=b['src'],src=i['src'],dst=j['src'],side=side,turn=turn,
                    rank=int(r.get('rank',0)),side_rank=int(r.get('side_rank',0))))
    if seq:write(OUT/'strip_pairs.csv',seq)
    print(sum(r['ok'] for r in positions),len(seq),sum(r['rank']==1 for r in seq),sum(r['rank']>0 for r in seq),sum(r['side_rank']>0 for r in seq))
if __name__=='__main__':main(Path(sys.argv[1]))
