"""Evaluate saved predictions. This is the first step to read the position key."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, json, sys, hashlib
import numpy as np
from trial_s09c3 import pages,maskmap,savecsv,sha
from shred_s09 import contacts
OUT=Path(__file__).parent/'docs/S09c4'
def table(path):
    with open(path) as f:return list(csv.DictReader(f))

def key(pdf):
    imgs=list(pages(pdf));m=maskmap(imgs[0].shape)
    rows=table(OUT/'../S09c3/key.csv')
    lut={(int(r['doc'][1:])-1,int(r['piece'])):int(r['label']) for r in rows}
    pairs=defaultdict(Counter)
    for d,a,b,n in contacts(m):pairs[min(a,b),max(a,b)][d,a,b]+=n
    samples={}
    for axis,aa,bb in [('x',m[:,:-1],m[:,1:]),('y',m[:-1,:],m[1:,:])]:
        y,x=np.where(aa!=bb)
        ids=aa[y,x]*1000+bb[y,x]
        order=ids.argsort()
        for subset in np.split(order,np.where(np.diff(ids[order]))[0]+1):
            a,b=divmod(int(ids[subset[0]]),1000)
            samples[axis,a,b]=y[subset],x[subset]
    base=[]
    for p in pairs.values():
        sizes={d:sum(v for k,v in p.items() if k[0]==d) for d in 'xy'}
        axis=max('xy',key=lambda d:sizes[d])
        (_,a,b),length=max(((k,v) for k,v in p.items() if k[0]==axis),key=lambda t:t[1])
        if length<8:continue
        y,x=samples[axis,a,b]
        for doc,im in enumerate(imgs):
            if (doc,a) not in lut or (doc,b) not in lut:continue
            i,j=lut[doc,a],lut[doc,b]
            dark=int(np.count_nonzero(im[y,x]<150))
            base.append((i,j,axis,dark))
    assert len(base)==11159
    return rows,base

def expected(a,b,axis,reverse,scale):
    f=int(a['flip']);r=f^int(b['flip'])
    side=('RL' if axis=='x' else 'BT')[f^int(reverse)]
    def offset(pos,size):
        u,v=int(a[size]),int(b[size])
        diff=(int(b[pos])-int(a[pos])+(v-u)*.5)*scale
        return (-diff if f else diff)+(round(u*scale)-round(v*scale))*.5
    return side,r,offset('x','w'),offset('y','h')

def evaluate(rows,base,path,scale):
    predictions=table(path)
    seen=set();whole=defaultdict(list);sides=defaultdict(list)
    by={}
    for p in predictions:
        i=int(p['id']);j=int(p['candidate']);s=p['side']
        assert i!=j and (i,s,j) not in seen and 0<i<=len(rows) and 0<j<=len(rows)
        seen.add((i,s,j));by[i,s,j]=p
        if 0<int(p['rank'])<=5:whole[i].append(j)
        sides[i,s].append(j)
    assert all(len(js)==len(set(js))<=5 for js in list(whole.values())+list(sides.values()))
    detail=[];hits={};s_hits=set()
    for i,j,axis,dark in base:
        for first,second,rev in ((i,j,0),(j,i,1)):
            a,b=rows[first-1],rows[second-1]
            side,r,x,y=expected(a,b,axis,rev,scale)
            p=by.get((first,side,second))
            ok=p is not None and int(p['turn'])==r
            rank=int(p['rank']) if ok and int(p['rank'])<=5 else 0
            srank=int(p['side_rank']) if ok and int(p['side_rank'])<=5 else 0
            err=round(max(abs(x-float(p['dx'])),abs(y-float(p['dy']))),3) if ok else -1
            q=dict(id=first,target=second,page=a['doc'],axis=axis,reverse=rev,source_dark=dark,side=side,turn=r,
                id5=int(second in whole[first]),hit1=int(rank==1),hit5=int(rank>0),
                safe5=int(bool(rank) and int(p['last'])<=5),aligned5=int(bool(rank) and err<=2),
                side1=int(srank==1),side5=int(srank>0),safe_side5=int(ok and int(p['side_last'])<=5),
                aligned_side5=int(ok and err<=2),rank=rank,side_rank=srank,maxerr=err)
            detail.append(q)
            if srank:s_hits.add((first,side,second))
            if rank:hits[first,second]=rank
    savecsv(path.with_name(path.stem+'_details.csv'),detail)
    def summarize(data):
        z={k:sum(r[k] for r in data) for k in ('id5','hit1','hit5','safe5','aligned5','side1','side5','safe_side5','aligned_side5')}
        return dict(total=len(data),**z)
    out={}
    for axis in ['all','x','y']:
        data=[r for r in detail if axis=='all' or r['axis']==axis]
        out[axis]=summarize(data)
        for tag,test in [('ink',True),('faint',False)]:
            out[axis+'_'+tag]=summarize([r for r in data if (r['source_dark']>=5)==test])
    for keyname in ('hit1','hit5','safe5','aligned5','side5','safe_side5'):
        ids=Counter(r['id'] for r in detail if r[keyname])
        out['pieces_'+keyname]=dict(found=len(ids),distribution=dict(sorted(Counter(ids[i] for i in range(1,len(rows)+1)).items())))
    out['queries']=dict(n=len(rows),with_target=len(set(r['id'] for r in detail)),returned=sum(map(len,whole.values())),
        nonempty=len(whole),side_returned=sum(map(len,sides.values())),sides_with_neighbors=len({(r['id'],r['side']) for r in detail}))
    out['undirected']={}
    for z in ('hit5','safe5','aligned5','side5','safe_side5'):
        out['undirected'][z]=dict(Counter(a[z]+b[z] for a,b in zip(detail[::2],detail[1::2])))
    out['by_page']={doc:summarize([r for r in detail if r['page']==doc]) for doc in sorted({r['page'] for r in detail})}
    tests={(int(r['left']),int(r['right'])):r for r in table(OUT/'../S09c3/choices.csv')}
    scores=[dict(example=tests[r['id'],r['target']]['id'],**r) for r in detail if (r['id'],r['target']) in tests]
    assert len(scores)==40
    out['prior40']=summarize(scores)
    savecsv(path.with_name(path.stem+'_prior40.csv'),sorted(scores,key=lambda q:int(q['example'])))
    for keyname in ('overall','per_side'):
        for cutoff in (1,5):
            pairs=set()
            for p in predictions:
                rank=int(p['rank' if keyname=='overall' else 'side_rank'])
                if 0<rank<=cutoff:pairs.add((int(p['id']),int(p['candidate']),int(p['turn'])))
            matched=[(i,j) for i,j,r in pairs if i<j and (j,i,r) in pairs]
            true={(u['id'],u['target']) for u in detail if 0<u['rank' if keyname=='overall' else 'side_rank']<=cutoff}
            out[keyname+'_mutual'+str(cutoff)]=dict(proposed=len(matched),good=sum((i,j) in true and (j,i) in true for i,j in matched))
    return out

def run(pdf,folder,extra=None):
    for line in (OUT/('reciprocal.sha256' if extra else 'predictions.sha256')).read_text().splitlines():
        h,p=line.split();assert sha(folder/p)==h
    rows,base=key(pdf)
    result={name:evaluate(rows,base,folder/(name+'.csv'),scale) for name,scale in [('plates',.57),('native',1.)]}
    (OUT/('reciprocal.json' if extra else 'results.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    for k,obj in result.items():
        print(k)
        for x in ('all','all_ink','all_faint','x','x_ink','y','prior40','queries','pieces_hit5','pieces_safe5','undirected','overall_mutual1','per_side_mutual1'):
            print(x,obj[x])
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
