"""S10l: matched shortlist budgets; protect page split and location diversity in C."""
import argparse,json,random,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import numpy as np
from scipy.ndimage import gaussian_filter1d
from retention_s10k import (feature_matrix,pool,shortlist,rank01,retain,ocr_score,geometry,boundary,canonical)
from global_s10h import load_board,record
from local_s10f import group_inputs,tile_images
from feedback_s10e import read,render

def distances(a,b,n):
    """Page labels are exchangeable; independently quotient permutation for each distance."""
    p=[]
    for z in [b,b[::-1]]:
        exact=(a==z)&(a<n)
        positional=1-exact.sum()/n
        page=sum(len(set(x.flat)&set(y.flat)-{n}) for x,y in zip(a,z))
        p.append((positional,1-page/n))
    return min(x[0] for x in p),min(x[1] for x in p)

def lexical_matrix(oc,ids):
    """TF-IDF character trigram vectors from observed tile OCR; not a language model."""
    docs=[]
    for i in ids:
        row=oc[i];t=row['text1'] if int(row['ori']) else row['text0']
        words=re.findall(r'[^\W\d_]{4,}',t.lower())
        docs.append(Counter(w[j:j+3] for w in words for j in range(len(w)-2)))
    df=Counter(k for d in docs for k in d)
    vocab={k:i for i,k in enumerate(sorted(k for k,v in df.items() if v>=2))}
    m=np.zeros((len(ids),len(vocab)))
    for i,d in enumerate(docs):
        for k,v in d.items():
            if k in vocab:m[i,vocab[k]]=np.log1p(v)*np.log((len(ids)+1)/(df[k]+1))
    m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-10)
    return m@m.T

def cohesion(b,S,n):
    a=[np.array([x for x in p.flat if x<n]) for p in b]
    within=[]
    for x in a:
        if len(x)>1:
            q=S[np.ix_(x,x)];within.append((q.sum()-np.trace(q))/(len(x)*(len(x)-1)))
    return float(np.mean(within)-S[np.ix_(*a)].mean()) if len(within)==2 else 0.

def line_profiles(tiles,n):
    out=[]
    for i in range(n):
        a=np.array(tiles[i].convert('L'));ink=(a<128)&(a>4)
        q=(ink[:,4:-4].sum(axis=1)/max(1,a.shape[1]-8))
        out.append(gaussian_filter1d(q,1.3))
    return np.vstack([out,np.zeros_like(out[0])])

def context(b,P,n):
    """Observed line phase across horizontal neighbours and across tile-row boundaries."""
    costs=[]
    for page in b:
        for i in range(6):
            row=page[i];q=P[row[row<n]]
            if len(q)<2:continue
            # Within a strip, printed lines should share a baseline.
            scale=np.linalg.norm(q,axis=1);valid=scale>1e-8
            if valid.sum()>1:
                z=q[valid]/scale[valid,None];m=z@z.T
                costs.append(float((m.sum()-np.trace(m))/(len(z)*(len(z)-1))))
        q=np.concatenate([P[r[r<n]].mean(axis=0) if np.any(r<n) else np.zeros(P.shape[1]) for r in page])
        peaks=np.flatnonzero((q[1:-1]>=q[:-2])&(q[1:-1]>q[2:])&(q[1:-1]>.035))+1
        # Merge nearby peaks; gap regularity of text lines across row boundaries.
        kept=[]
        for i in peaks:
            if kept and i-kept[-1]<12:
                if q[i]>q[kept[-1]]:kept[-1]=i
            else:kept.append(i)
        gaps=np.diff(kept)
        if len(gaps)>=5:
            med=np.median(gaps);costs.append(float(1/(1+np.mean(np.abs(gaps-med))/max(1,med))))
    return float(np.mean(costs)) if costs else 0.

def diversified(boards,parent,gs,bs,cs,ls,n,limit=12):
    quality=.40*rank01(gs)+.20*rank01(bs)+.25*rank01(cs)+.15*rank01(ls)
    pi=next(i for i,b in enumerate(boards) if np.array_equal(canonical(parent),b))
    picks=[pi]
    for v in [gs,gs,bs,cs,ls]:
        j=next((int(i) for i in np.argsort(-v,kind='stable') if i not in picks),None)
        if j is not None and len(picks)<limit:picks.append(j)
    while len(picks)<min(limit,len(boards)):
        scores=[]
        for i,b in enumerate(boards):
            if i in picks:continue
            ds=[distances(b,boards[k],n) for k in picks]
            # Reserve budget for both alternative absolute placements and alternative page splits.
            dist=min(.60*x+.40*y for x,y in ds)
            scores.append((.50*quality[i]+.50*dist,-i,i))
        picks.append(max(scores)[2])
    return picks

def retain_new(sc,boards,n):
    g=rank01([x['geometry'] for x in sc]);b=rank01([x['boundary'] for x in sc]);o=rank01([x['ocr'] for x in sc]);c=rank01([x['context'] for x in sc]);l=rank01([x['lexical'] for x in sc])
    qs=.30*g+.20*b+.20*o+.20*c+.10*l
    picks=[int(np.argmax(g)),next(int(i) for i in np.argsort(-qs,kind='stable') if i!=int(np.argmax(g)))]
    cand=[]
    for i in range(len(sc)):
        if i not in picks:
            ds=[distances(boards[i],boards[j],n) for j in picks]
            cand.append((.55*qs[i]+.45*min(.60*x+.40*y for x,y in ds),-i,i))
    picks.append(max(cand)[2])
    return picks

def run(inventory,pred,ocr,initial,candidates,out,private):
    g='C';out=Path(out);out.mkdir(exist_ok=False,parents=True);private=Path(private);private.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path(initial).read_text());m=json.loads(Path(candidates).read_text())
    inv,ids,ori,H,V,parent,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
    tiles=tile_images(inv,ori,Path(inventory).parent);F=feature_matrix(tiles,n);P=line_profiles(tiles,n)
    S=lexical_matrix({r['id']:r for r in read(ocr)},ids)
    parents=[parent]+[load_board(l,ids) for l in data if l['group']==g and l['arm']==3]+[load_board(l,ids) for l in m[g].values()]
    boards=pool(parents,H,V,F);base,gs,bs=shortlist(boards,parent,H,V,F)
    cs=np.array([context(b,P,n) for b in boards]);ls=np.array([cohesion(b,S,n) for b in boards])
    new=diversified(boards,parent,gs,bs,cs,ls,n)
    ix=list(dict.fromkeys(base+new))
    with ThreadPoolExecutor(max_workers=6) as ex:ocrres=dict(zip(ix,ex.map(lambda i:ocr_score(boards[i],tiles),ix)))
    full=[record(g,60,i+1,z,ids,H,V) for i,z in enumerate(boards)];ret=[];mp={};scores={'pool_count':len(boards),'unique_ocr':len(ix)}
    for arm,picks,shortarm,toparm in [('control',base,61,63),('diverse',new,62,64)]:
        short=[boards[i] for i in picks]
        sc=[dict(pool_index=i+1,geometry=float(gs[i]),boundary=float(bs[i]),context=float(cs[i]),lexical=float(ls[i]),**ocrres[i]) for i in picks]
        scores[arm]=sc
        ret.extend(record(g,shortarm,k+1,z,ids,H,V) for k,z in enumerate(short))
        ii=retain(sc)[1] if arm=='control' else retain_new(sc,short,n)
        labels=list('UVW');random.Random(61277+toparm).shuffle(labels);mp[arm]={};(out/arm).mkdir()
        for k,(i,lab) in enumerate(zip(ii,labels)):
            z=short[i];l=dict(record(g,toparm,k+1,z,ids,H,V),pool_index=picks[i]+1)
            mp[arm][lab]=l;ret.append(l);render(z,ids,inv,ori,Path(inventory).parent,out/arm/f'C_{lab}')
    for name,obj in [('full',full),('retained',ret),('map',mp),('scores',scores)]:
        (private/f'{name}.json').write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','initial','candidates','out','private']:p.add_argument(k)
    run(**vars(p.parse_args()))
