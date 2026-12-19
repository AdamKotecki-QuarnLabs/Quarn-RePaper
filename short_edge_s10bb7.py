"""Fixed short-edge length and archival true-pose-local diagnostics, no P5."""
import argparse,json,math,zipfile,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d
from transfer_s10bb6 import GROUPS,DIGEST,profiles,cues,save,digest
from uncertain_s10bb5 import dataset,core,loss

LENGTHS=(16,32,64,128)
STRIP_METHODS=('shape','ink','combined','stroke')
PHYSICAL_METHODS=('geometry','stroke','mixed')
GRID=(-12,-6,0,6,12)

def maxcos(v,lag=6):
    v=np.asarray(v,dtype=float)
    v=v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
    r,l=v[:,1],v[:,0];n=r.shape[-1]
    out=r@l.T
    for i in range(1,min(lag,n-1)+1):
        out=np.maximum(out,r[:,i:]@l[:,:-i].T)
        out=np.maximum(out,r[:,:-i]@l[:,i:].T)
    return np.round(out,10)

def strips_predict(root,out):
    result={}
    for g,n in GROUPS.items():
        with np.load(Path(root)/f'{g}.npz',allow_pickle=False) as z:
            ims=[z[f'i{i}'] for i in range(n)]; masks=[z[f'm{i}'] for i in range(n)]
        old=np.array([profiles(m,np.array(Image.fromarray(im).convert('L'))) for im,m in zip(ims,masks)])
        old-=uniform_filter1d(old,33,axis=-1)
        new=np.array([cues(im,m)[0] for im,m in zip(ims,masks)])
        length=min(old.shape[-1],new.shape[-1]);old=old[...,:length];new=new[...,:length]
        result[g]={}
        for size in (*LENGTHS,length):
            starts=[0] if size==length else [max(0,min(length-size,round(f*length-size/2))) for f in (.25,.5,.75)]
            rows=[]
            for start in starts:
                end=start+size
                a=maxcos(old[:,:,0,start:end]);b=maxcos(old[:,:,1,start:end]);c=maxcos(new[:,:,start:end])
                rows.append(dict(start=start,methods=dict(shape=a.tolist(),ink=b.tolist(),combined=np.round((a+b)*.5,10).tolist(),stroke=c.tolist())))
            result[g][str(size*4) if size!=length else 'full']=rows
    save(out,result)

def midrank(v,others):
    a=np.round(v,10);b=np.round(np.array(others),10)
    return 1+int((b>a).sum())+.5*int((b==a).sum())

def stats(ranks):
    a=np.array(ranks,float)
    return dict(n=len(a),top1=int((a<=1).sum()),top3=int((a<=3).sum()),top12=int((a<=12).sum()),mrr=float(np.mean(1/a)),mean_rank=float(a.mean()))

def strips_assess(source,mapping,pred,out):
    if digest(source)!=DIGEST:raise ValueError('wrong source')
    m=json.loads(Path(mapping).read_text());p=json.loads(Path(pred).read_text())
    rows={};agg={}
    with zipfile.ZipFile(source) as z:
        for g,n in GROUPS.items():
            seq=list(map(int,z.read(f'DocDataset/stripes/{g}/order.txt').split()))
            if sorted(seq)!=list(range(n)) or sorted(m[g])!=list(range(n)):raise ValueError('bad order')
            order=[m[g].index(i) for i in seq];rows[g]={}
            for size,windows in p[g].items():
                ranks={k:[] for k in STRIP_METHODS}
                for w in windows:
                    for k,v in w['methods'].items():
                        mat=np.array(v)
                        ranks[k].extend(midrank(mat[a,b],mat[a,[i for i in range(n) if i not in (a,b)]]) for a,b in zip(order,order[1:]))
                rows[g][size]={k:stats(r) for k,r in ranks.items()}
                for k,r in ranks.items():agg.setdefault(size,{}).setdefault(k,[]).extend(r)
    save(out,dict(groups=rows,summary={s:{k:stats(r) for k,r in v.items()} for s,v in agg.items()}))

def edge(im,m,bottom):
    h,w=m.shape; xx=np.arange(w); valid=m.any(0)
    y=h-1-m[::-1].argmax(0) if bottom else m.argmax(0)
    yy=y[:,None]+(-1 if bottom else 1)*np.arange(2,9)
    inside=(yy>=0)&(yy<h);yy=yy.clip(0,h-1)
    ok=inside&m[yy,xx[:,None]]&valid[:,None]
    pix=im[yy,xx[:,None],:3].mean(-1)
    if not ok.any():return np.zeros(w),np.zeros(w,bool)
    white=max(float(np.percentile(pix[ok],85)),1.)
    a=(np.maximum(0,(white-pix)/white)*ok).sum(1)/np.maximum(1,ok.sum(1))
    avail=ok.sum(1)>=4
    a=uniform_filter1d(a*avail,12)
    return a,avail

def stroke_at(a,b,dx):
    va,ma=a;vb,mb=b;start=max(0,dx);end=min(len(va),dx+len(vb))
    if end<=start:return 0.
    valid=ma[start:end]&mb[start-dx:end-dx]
    coverage=valid.sum()/max(1,min(ma.sum(),mb.sum()))
    if valid.sum()<12 or coverage<.5:return 0.
    x=va[start:end][valid];y=vb[start-dx:end-dx][valid]
    den=np.linalg.norm(x)*np.linalg.norm(y)
    return float(np.clip(x@y/den,0,1)*coverage) if den>1e-10 else 0.

def load_image(root,ds,r):
    p=Path(root)/ds/'pieces'/f"{r['id']}.png"
    if r.get('sha256') and digest(p)!=r['sha256']:raise ValueError('bad image hash')
    return np.array(Image.open(p).convert('RGBA'))

def pose_scores(a,b,dx,dy):
    am=a[...,3]>=128;bm=b[...,3]>=128;ac=core(am)
    ae=edge(a,am,True);results=[]
    for turn in (0,1):
        bb=b if turn==0 else b[::-1,::-1].copy();mm=bb[...,3]>=128;bc=core(mm);be=edge(bb,mm,False)
        for x in GRID:
            stroke=stroke_at(ae,be,dx+x)
            for y in GRID:
                geo=math.exp(-min(100,loss(am,mm,ac,bc,dx+x,dy+y)))
                results.append(dict(turn=turn,dx=dx+x,dy=dy+y,geometry=geo,stroke=stroke,mixed=.5*(geo+stroke)))
    return {k:max(results,key=lambda r:(round(r[k],10),r['geometry'])) for k in PHYSICAL_METHODS}

def physical_run(root,controls,oldrows,out):
    ds=dataset(Path(root));idx={g:{r['id']:r for r in v} for g,v in ds.items()}
    review={r['review_id']:r for r in json.loads(Path(controls).read_text())['controls'] if r['review']=='confirmed'}
    old=json.loads(Path(oldrows).read_text());rows=[]
    for row in old:
        c=review[row['review']];q=c['case'];g=c['dataset']
        if (row['src'],row['dst'])!=(q['src'],q['dst']):raise ValueError('mismatched archived case')
        dx=round(np.mean([r['dx'] for r in q['references']]));dy=round(np.mean([r['dy'] for r in q['references']]))
        a=load_image(root,g,idx[g][q['src']]);a=a if not q['src_turn'] else a[::-1,::-1].copy()
        cand=[dict(id=q['dst'],dataset=g,category='true')]+[dict(id=r['id'],dataset=r['dataset'],category=r['category']) for r in row['negatives']]
        for z in cand:z['poses']=pose_scores(a,load_image(root,z['dataset'],idx[z['dataset']][z['id']]),dx,dy)
        rowout=dict(review=row['review'],dataset=g,phase=row['phase'],dx=dx,dy=dy,turn=q['dst_turn'],candidates=cand)
        rows.append(rowout);print(row['review'],g,len(cand),flush=True)
    summary={}
    for phase in ('development','test'):
        subset=[r for r in rows if r['phase']==phase];summary[phase]={}
        for k in PHYSICAL_METHODS:
            ranks=[];ok=[]
            for r in subset:
                p=r['candidates'][0]['poses'][k]
                ranks.append(midrank(p[k],[z['poses'][k][k] for z in r['candidates'][1:]]))
                ok.append(p['turn']==r['turn'] and abs(p['dx']-r['dx'])<=6 and abs(p['dy']-r['dy'])<=6)
            summary[phase][k]=dict(**stats(ranks),pose_correct=sum(ok),xy_top1=sum(a<=1 and b for a,b in zip(ranks,ok)),xy_top3=sum(a<=3 and b for a,b in zip(ranks,ok)),ranks=ranks)
    save(out,dict(rows=rows,summary=summary))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['strips_predict','strips_assess','physical_run']);p.add_argument('args',nargs='+');a=p.parse_args()
    globals()[a.stage](*a.args)
