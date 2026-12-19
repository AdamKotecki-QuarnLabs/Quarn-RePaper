"""Vectorized, label-free retrieval of perpendicular short edges (S10ay).
All candidate orientations are scored before shortlist; equal output budget,
not equal CPU budget. No matching labels or reference coordinates in scorer.
"""
from pathlib import Path
import numpy as np
from evaluate_s10ax import frozen,load,reverse,sha
import json,time

MODES=('shape','paper','fused')
SHIFTS=range(-24,25)

def make_profiles(images):
    ns=frozen();P=[];Q=[];colors=[]
    for image in images:
        for a in (image,image[::-1,::-1]):
            t=a.transpose(1,0,2).copy()
            P.append(ns['profile'](t,True));Q.append(ns['profile'](t,False))
            # Estimate paper color from central, bright opaque substrate pixels.
            pix=a[(a[:,:,3]>=128)&(a[:,:,:3].mean(axis=2)>175),:3]
            colors.append(np.median(pix,axis=0) if len(pix)>=20 else np.array([np.nan]*3))
    return P,Q,np.asarray(colors,dtype=np.float32)

def pack(profiles):
    width=max(p.shape[1] for p in profiles)+48
    data=np.zeros((len(profiles),4,width),dtype=np.float32)
    pads=[]
    for i,p in enumerate(profiles):
        left=(width-p.shape[1])//2;pads.append(left)
        data[i,:,left:left+p.shape[1]]=p
    return data,np.asarray(pads)

def search(root,B,T,packed,pads,colors):
    """Return max scores and native working-resolution offsets for every orientation."""
    p=B[root];n=int(p[0].sum());N=len(T);L=p.shape[1]
    scores=np.full((3,N),-np.inf,'f');dx=np.zeros((3,N),int);dy=np.zeros((3,N),float)
    if n<8:return scores,dx,dy
    left=(packed.shape[2]-L)//2
    m=packed[:,0].sum(1)
    eligible=(m>=8)&(m/n>=.55)&(m/n<=1.8)&(np.arange(N)//2!=root//2)
    js=np.flatnonzero(eligible)
    if not len(js):return scores,dx,dy
    cand=packed[js];lens=m[js];minsup=np.minimum(n,lens)
    paper=np.exp(-np.linalg.norm(colors[js]-colors[root],axis=1)/32)
    paper=np.where(np.isfinite(paper),paper,.5)
    width_pen=np.exp(-abs(np.log(lens/n)))
    for shift in SHIFTS:
        q=cand[:,:,left-shift:left-shift+L]
        ok=(p[0][None,:]>0)&(q[:,0]>0);cnt=ok.sum(1);den=np.maximum(cnt,1)
        valid=cnt>=np.maximum(8,.60*minsup)
        if not valid.any():continue
        d=p[1][None,:]+1-q[:,1]
        avg=(d*ok).sum(1)/den
        residual=abs(d-avg[:,None])
        shape=np.exp(-(np.minimum(residual,15)*ok).sum(1)/den/3)
        grad=(abs(np.diff(d,axis=1))* (ok[:,1:]&ok[:,:-1])).sum(1)/np.maximum(1,(ok[:,1:]&ok[:,:-1]).sum(1))
        grad=np.exp(-grad/2)
        vote=((residual<=3)&ok).sum(1)/den
        # Flat edges do not provide strong evidence for an individual match.
        pa=p[1][None,:];qa=q[:,1]
        pav=(pa*ok).sum(1)/den;qav=(qa*ok).sum(1)/den
        amp=np.minimum(np.sqrt((((pa-pav[:,None])**2)*ok).sum(1)/den),np.sqrt((((qa-qav[:,None])**2)*ok).sum(1)/den))
        info=.65+.35*np.minimum(amp/4,1)
        cover=cnt/np.maximum(n,lens)
        s=(.50*shape+.25*grad+.25*vote)*(.65+.35*cover)*width_pen**.30*info
        u=p[2][None,:]*ok;v=q[:,2]*ok
        power=(u*u+v*v).sum(1);dice=2*(u*v).sum(1)/np.maximum(power,1e-6)
        ink=.5+np.minimum(power/5,1)*(dice-.5)
        c=(.65*paper+.35*ink)*(.65+.35*cover)*width_pen**.30
        for k,r in enumerate((s,c,.70*s+.30*c)):
            improve=valid&(r>scores[k,js])
            ix=js[improve];scores[k,ix]=r[improve]
            dx[k,ix]=pads[ix]+shift-left;dy[k,ix]=avg[improve]
    return scores,dx,dy

def frozen_rerank(root,short,B,T,ns,limit):
    p=B[root];n=ns['desc'](p)[1];best=[]
    for j in short:
        q=T[int(j)];m=ns['desc'](q)[1]
        if min(n,m)<8:continue
        minrow=max(8,int(.60*min(n,m)))
        # Identical local search to S10aw.
        center=int(round((p.shape[1]-q.shape[1])/2));radius=max(2,int(min(n,m)*.18))
        cand=[]
        for l in range(center-radius,center+radius+1):
            y=ns['offset'](p,q,l,minrow)
            if y is not None:cand.append((ns['seam_score'](p,q,l,minrow),l,y))
        if cand:
            s,x,y=max(cand,key=lambda g:g[0]);best.append((int(j),int(x),int(y),float(s)))
    best.sort(key=lambda t:(-t[3],t[0],t[1]))
    return unique(best,limit)

def unique(options,limit):
    out=[];seen=set()
    for x in options:
        if x[0]//2 in seen:continue
        seen.add(x[0]//2);out.append(x)
        if len(out)==limit:break
    return out

def query(root,B,T,packed,pads,colors,ns):
    scores,dx,dy=search(root,B,T,packed,pads,colors)
    results={}
    for k,mode in enumerate(MODES):
        order=np.argsort(-scores[k],kind='stable')
        order=order[np.isfinite(scores[k,order])]
        result={'oriented_order':order[:200].tolist(),'candidate_count':len(order),'predictions':{}}
        for budget,limit in [(32,4),(200,50)]:
            selected=order[:budget]
            native=unique([(int(j),int(dx[k,j]),float(dy[k,j]),float(scores[k,j])) for j in selected],limit)
            result['predictions'][str(budget)]={'native':native,'frozen':frozen_rerank(root,selected,B,T,ns,limit)}
        results[mode]=result
    return results

def run(root,folders):
    p=root/'key.json';assert sha(p)==(root/'key.sha256').read_text().split()[0]
    keys=json.loads(p.read_text());out={};t0=time.monotonic()
    for ds,folder,scale in zip(('p2','p3','p4'),folders,(.5,1,1)):
        ids,imgs,w,h=load(folder,scale);idx={v:i for i,v in enumerate(ids)}
        B,T,colors=make_profiles(imgs);packed,pads=pack(T);ns=frozen()
        roots=sorted({2*idx[r['src']]+r['src_turn'] for r in keys[ds]}|{2*idx[r['dst']]+(r['dst_turn']^1) for r in keys[ds]})
        pred={}
        for i,a in enumerate(roots):
            pred[str(a)]=query(a,B,T,packed,pads,colors,ns)
            if i%4==0:print(ds,i+1,len(roots),round(time.monotonic()-t0,1),flush=True)
        po=root/f'{ds}_predictions.json';po.write_text(json.dumps({'ids':ids,'scale':scale,'roots':pred},separators=(',',':'))+'\n')
        (root/f'{ds}_predictions.sha256').write_text(sha(po)+'  '+po.name+'\n')
        # Separate evaluation step only after predictions are persisted.
        rows=[]
        for r in keys[ds]:
            for direction,q in enumerate([r,reverse(r,w,h)]):
                a=2*idx[q['src']]+q['src_turn'];j=2*idx[q['dst']]+q['dst_turn']
                row=dict(case=r['case'],direction=direction,strict=r['strict'],src=q['src'],dst=q['dst'],modes={})
                for mode in MODES:
                    p=pred[str(a)][mode];order=p['oriented_order']
                    counts={'oriented_rank':order.index(j)+1 if j in order else None,'candidate_count':p['candidate_count']}
                    for budget in ('32','200'):
                        counts[budget]={}
                        for method,opts in p['predictions'][budget].items():
                            match=None
                            for pos,(b,x,y,s) in enumerate(opts,1):
                                if b//2==j//2:
                                    ex,ey=abs(x/scale-q['dx']),abs(y/scale-q['dy'])
                                    match=dict(rank=pos,orientation=bool(b==j),aligned=bool(b==j and ex<=10 and ey<=15),dx_error=ex,dy_error=ey,score=s);break
                            counts[budget][method]=match
                    row['modes'][mode]=counts
                rows.append(row)
        out[ds]=dict(pool=len(ids),roots=len(roots),rows=rows)
        print(ds,'done',round(time.monotonic()-t0,1),flush=True)
    (root/'results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]),[Path(p) for p in sys.argv[2:]])
