"""Exploratory 2x2 closure on all mutual lateral pairs. No reference needed."""
import json,gzip,sys
import numpy as np
from sides_s08l2 import OUT,edge,parts,Path,save

def tip(im,top):
    m=im[:,19:78,3]>0
    return np.median(m.argmax(0)) if top else len(im)-1-np.median(m[::-1].argmax(0))

def four(folder):
    im={k+s:a for k,v in parts(folder) for s,a in [('U',v),('D',v[::-1,::-1])]}
    a=dict(np.load(OUT/'sides.npz'))
    labels=a['labels'].tolist();S=a['score'];D=a['shift']
    ranks={r['end']:r['joint'] for r in json.load(gzip.open(OUT/'ends.json.gz'))}
    profiles={k:[edge(img,False),edge(img,True)] for k,img in im.items()}
    y={k:[tip(img,True),tip(img,False)] for k,img in im.items()}
    def below(k):
        end=k[:4]+('B' if k[-1]=='U' else 'T')
        return [s[:4]+('U' if s[-1]=='T' else 'D') for s in ranks[end][:10]]
    summary=[];allsets=[]
    for i,j in enumerate(S.argmax(1)):
        if S[i,j]<0 or S[:,j].argmax()!=i:
            continue
        l,r=labels[i],labels[j]
        combos=[]
        for u,b in enumerate(below(l),1):
            for v,c in enumerate(below(r),1):
                if len({k[:4] for k in (l,r,b,c)})<4:
                    continue
                dy1=y[l][1]+1-y[b][0];dy2=y[r][1]+1-y[c][0]
                delta=int(round(D[i,j]+dy2-dy1))
                p=profiles[b][1];q=profiles[c][0]
                scores=[]
                for t in range(delta-8,delta+9):
                    if min(len(im[b]),len(im[c])+t)-max(0,t)<160:
                        continue
                    a0=max(t,0);b0=max(-t,0);n=512-abs(t)
                    cross=(p[:,a0:a0+n]*q[:,b0:b0+n]).sum(1)
                    scores.append((float(cross@[1.,.35,.15]),t))
                if not scores:
                    continue
                s,t=max(scores)
                combos.append(dict(left=l,right=r,below_left=b,below_right=c,
                                   left_rank=u,right_rank=v,top_lag=int(D[i,j]),predicted=delta,lag=t,
                                   score=round(s-.05*np.log(u*v),6)))
        combos.sort(key=lambda r:-r['score'])
        if combos:
            for rank,row in enumerate(combos,1):
                row['rank']=rank
            allsets.extend(combos)
            summary.append(combos[0])
    save(OUT/'cycles.csv',summary)
    save(OUT/'options.csv',allsets)
if __name__=='__main__':
    four(Path(sys.argv[1]))
