"""Frozen vertical retrieval diagnostic; reference key never used to score candidates."""
import ast,csv,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d as smooth

HOME=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def frozen():
    # Extract the exact four pure kernel functions and shortlist implementation.
    # This avoids loading training-only torch dependencies in an inference diagnostic.
    ns={'np':np,'smooth':smooth,'NSHORT':16,'VERT':4}
    for file,names in [('geometry_s10av.py',{'profile','local'}),('context_s10aw.py',{'desc','offset','seam_score','vertical_options'})]:
        tree=ast.parse((HOME/file).read_text());mod=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[])
        assert len(mod.body)==len(names)
        exec(compile(mod,file,'exec'),ns)
    return ns

def strict(r):
    return all(g is not None and abs(g['median'])<=10 and g['q10']>=-14 and g['q90']<=30 for g in r['mask_gap'])

def reverse(r,w,h):
    a,b=r['src'],r['dst']
    return dict(src=b,dst=a,src_turn=r['dst_turn']^1,dst_turn=r['src_turn']^1,dx=r['dx']+w[b]-w[a],dy=r['dy']+h[b]-h[a])

def seal(root):
    keys={}
    for ds in ('p2','p3','p4'):
        rs=json.loads((root/ds/'provisional.json').read_text())
        for i,r in enumerate(rs,1):
            r['case']=i;r['strict']=strict(r);r['visual_references']={'p2':0,'p3':2,'p4':1}[ds]
        keys[ds]=rs
    p=root/'key.json';p.write_text(json.dumps(keys,indent=2)+'\n');(root/'key.sha256').write_text(sha(p)+'  key.json\n')
    return keys

def load(folder,scale):
    w={};h={};ids=[];imgs=[]
    for r in csv.DictReader((folder/'pieces.csv').open()):
        if int(r['review']):continue
        ident=r['id'];f=folder/'pieces'/f'{ident}.png';assert sha(f)==r['sha256']
        im=Image.open(f).convert('RGBA');w[ident],h[ident]=im.size
        if scale!=1:
            # BOX approximation to cv2.INTER_AREA (P2 is explicitly diagnostic only).
            im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.BOX)
        ids.append(ident);imgs.append(np.asarray(im))
    return ids,imgs,w,h

def evaluate(folder,scale,key):
    ns=frozen();ids,imgs,w,h=load(folder,scale);idx={v:i for i,v in enumerate(ids)}
    T=[];B=[]
    for im in imgs:
        for a in (im,im[::-1,::-1]):
            t=a.transpose(1,0,2).copy();T.append(ns['profile'](t,False));B.append(ns['profile'](t,True))
    f,l=zip(*(ns['desc'](p) for p in T));f=np.stack(f);l=np.asarray(l)
    results=[]
    for r in key:
        for direction,q in enumerate([r,reverse(r,w,h)]):
            a=2*idx[q['src']]+q['src_turn'];j=2*idx[q['dst']]+q['dst_turn'];v,n=ns['desc'](B[a])
            dist=np.mean((f-v)**2,axis=1)+.30*np.abs(np.log(np.maximum(l,1)/max(1,n)))
            dist[(l<8)|(np.arange(len(l))//2==a//2)]=np.inf
            order=np.argsort(dist,kind='stable');rank=next((k+1 for k,b in enumerate(order) if b==j and np.isfinite(dist[b])),None)
            phy=[];seen=set()
            for b in order:
                if not np.isfinite(dist[b]):break
                if b//2 not in seen:phy.append(b//2);seen.add(b//2)
            physical=phy.index(j//2)+1 if j//2 in seen else None
            row=dict(case=r['case'],strict=r['strict'],direction=direction,src=q['src'],dst=q['dst'],src_turn=q['src_turn'],dst_turn=q['dst_turn'],dx=q['dx'],dy=q['dy'],descriptor_oriented_rank=rank,descriptor_id_rank=physical)
            for name,short,k in [('baseline',16,4),('wide',100,50)]:
                ns['NSHORT']=short;ns['VERT']=k
                options=ns['vertical_options'](a,B,T,f,l);found=None
                for pos,(b,dx,dy,s) in enumerate(options,1):
                    if b//2==j//2:
                        ex=abs(dx/scale-q['dx']);ey=abs(dy/scale-q['dy'])
                        found=dict(rank=pos,orientation=bool(b==j),dx_error=ex,dy_error=ey,dx=dx/scale,dy=dy/scale,score=s,aligned=bool(b==j and ex<=10 and ey<=15));break
                row[name]=found
            results.append(row)
    return dict(pool=len(ids),scale=scale,rows=results)
def metrics(rows):
    out={'n':len(rows)}
    for label,field,k in [('base4','baseline',4),('wide4','wide',4),('wide12','wide',12),('wide50','wide',50)]:
        rr=[r[field] for r in rows if r[field] and r[field]['rank']<=k]
        out[label]={'id':len(rr),'orientation':sum(x['orientation'] for x in rr),'aligned':sum(x['aligned'] for x in rr)}
    out['descriptor32']=sum(r['descriptor_oriented_rank'] is not None and r['descriptor_oriented_rank']<=32 for r in rows)
    out['descriptor200']=sum(r['descriptor_oriented_rank'] is not None and r['descriptor_oriented_rank']<=200 for r in rows)
    return out

if __name__=='__main__':
    import sys
    root=Path(sys.argv[1]);folders=[Path(p) for p in sys.argv[2:]]
    p=root/'key.json';assert sha(p)==(root/'key.sha256').read_text().split()[0]
    keys=json.loads(p.read_text());out={}
    for ds,folder,scale in zip(('p2','p3','p4'),folders,(.5,1,1)):
        out[ds]=evaluate(folder,scale,keys[ds]);r=out[ds]['rows'];out[ds]['summary']={'all':metrics(r),'strict':metrics([x for x in r if x['strict']])};print(ds,out[ds]['pool'],out[ds]['summary'],flush=True)
    (root/'results.json').write_text(json.dumps(out,indent=2)+'\n')
