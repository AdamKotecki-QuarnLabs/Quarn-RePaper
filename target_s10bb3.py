"""Reference-window retrieval across whole P5 pool; not reconstruction model."""
import argparse,csv,json,hashlib,time,collections
from pathlib import Path
from multiprocessing import get_context
import cv2,numpy as np
from PIL import Image
import register_s10bb2 as reg
from register_s10bb import ink
from key_s10bb2 import in_group,pair
from key_s10ax import box
SCALES=(.3025,.3275,.3525)
GRID=(14,32)
XFRAC=(-1,-.5,0,.5,1)
GAPS=(-6.,0.,6.)
VIEWS=('original','reconstructed')
TOP=8
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def normalized(im):
    m=cv2.erode((im[...,3]>=128).astype(np.uint8),np.ones((3,3),np.uint8))
    m=(cv2.resize(m.astype('f'),GRID,interpolation=cv2.INTER_AREA)>.65).astype(np.float32)
    v=cv2.resize(ink(im),GRID,interpolation=cv2.INTER_AREA)*m
    if m.sum()<25 or (v*v).sum()<1:return None
    return v.ravel(),m.ravel()
def scores(v,m,patch,coverage):
    # Rows are oriented fragments, columns are positions. Masked cosine similarity.
    num=v@patch.T;den=(m@(patch*patch).T)*(v*v).sum(1)[:,None]
    z=np.divide(num,np.sqrt(np.maximum(den,1e-8)),out=np.zeros_like(num),where=den>1e-6)
    cov=(m@coverage.T)/m.sum(1)[:,None]
    z[cov<.82]=-1
    return np.clip(z,-1,1)
def patch(ref,center,w,h):
    x,y=center;gx=(np.arange(GRID[0],dtype=np.float32)+.5)/GRID[0]*w+x-w/2
    gy=(np.arange(GRID[1],dtype=np.float32)+.5)/GRID[1]*h+y-h/2
    mx,my=np.meshgrid(gx,gy)
    return tuple(cv2.remap(a,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).ravel() for a in ref[:2])
def windows(anchor,view,sz,dim,direction):
    r=anchor[view][0];w,h=dim;aw,ah=sz[0]*r['scale'],sz[1]*r['scale']
    extent=max(0,(aw+w)/2-.6*min(aw,w))
    return [(r['x']+xf*extent,r['y']+direction*((ah+h)/2+gap)) for xf in XFRAC for gap in GAPS]
def buckets(table,folder):
    groups=collections.defaultdict(list);unscorable=[]
    for r in table:
        p=folder/'pieces'/f"{r['id']}.png";assert sha(p)==r['sha256']
        im=np.array(Image.open(p));h,w=im.shape[:2]
        t=normalized(im)
        if t is None:unscorable.append(r['id']);continue
        for turn in (0,1):
            v,m=t if turn==0 else (t[0].reshape(GRID[1],GRID[0])[::-1,::-1].ravel(),t[1].reshape(GRID[1],GRID[0])[::-1,::-1].ravel())
            for s in SCALES:
                dim=(max(4,round(w*s/4)*4),max(4,round(h*s/4)*4))
                groups[dim].append((r['id'],turn,s,v,m))
    return groups,unscorable
def propose(table,folder,refdir,calfile,anchors,out):
    reg.init(folder,refdir,calfile);start=time.monotonic();groups,unscorable=buckets(table,folder)
    roots=[(r,d,Image.open(folder/'pieces'/f"{r['id']}.png").size) for r in anchors for d in (-1,1)]
    ranking=collections.defaultdict(dict)
    for i,(dim,items) in enumerate(sorted(groups.items())):
        v=np.stack([q[3] for q in items]);m=np.stack([q[4] for q in items])
        vals=[]
        for view in VIEWS:
            pp=[];cc=[]
            for a,d,sz in roots:
                ref=reg.REFS[a[view][0]['page'],view]
                for xy in windows(a,view,sz,dim,d):
                    p,c=patch(ref,xy,*dim);pp.append(p);cc.append(c)
            z=scores(v,m,np.asarray(pp),np.asarray(cc)).reshape(len(items),len(roots),len(XFRAC)*len(GAPS))
            vals.append(z)
        # Each view maximized independently; both-view mode requires the same normalized offset.
        modes={'original':vals[0].max(2),'reconstructed':vals[1].max(2),'joint':np.minimum(vals[0],vals[1]).max(2)}
        for mode,z in modes.items():
            for j,(a,d,sz) in enumerate(roots):
                key=(a['id'],d,mode);target=ranking[key]
                # We keep best per physical ID across orientations, scales, size buckets.
                for k in np.argpartition(z[:,j],-min(len(items),TOP*6))[-min(len(items),TOP*6):]:
                    id,t,s=items[k][:3];score=float(z[k,j])
                    if id==a['id'] or score<.45:continue
                    if id not in target or score>target[id]['score']:target[id]=dict(id=id,turn=t,scale=s,score=score,dim=dim)
                if len(target)>TOP*3:
                    ranking[key]=dict(sorted(target.items(),key=lambda x:-x[1]['score'])[:TOP*2])
        if i%10==0:print('bucket',i,len(groups),round(time.monotonic()-start,1),flush=True)
    records=[dict(root=k[0],direction=k[1],mode=k[2],candidates=sorted(v.values(),key=lambda q:-q['score'])[:TOP]) for k,v in sorted(ranking.items())]
    data=dict(pool=len(table),unscorable=unscorable,buckets=len(groups),roots=len(roots),scales=list(SCALES),top=TOP,records=records,seconds=time.monotonic()-start)
    (out/'proposals.json').write_text(json.dumps(data,indent=2)+'\n');return data
def verify(data,table,folder,refdir,calfile,out,workers,prior):
    roots={q['id'] for q in prior if in_group(q,json.loads(calfile.read_text()))}
    ids={c['id'] for r in data['records'] for c in r['candidates']}-roots
    table={r['id']:r for r in table};start=time.monotonic();rows=[]
    # Reuse frozen S10bb2 global registration for IDs already examined.
    old={r['id']:r for r in prior}
    reused=[old[i] for i in sorted(ids&old.keys())]
    todo=[dict(table[i],sample='target_s10bb3') for i in sorted(ids-old.keys())]
    with get_context('fork').Pool(workers,initializer=reg.init,initargs=(folder,refdir,calfile)) as pool:
        with (out/'verification.jsonl').open('w') as f:
            for i,r in enumerate(pool.imap(reg.one,todo,chunksize=1),1):
                rows.append(r);f.write(json.dumps(r)+'\n');f.flush()
                if i%50==0 or i==len(todo):print('global',i,len(todo),sum(bool(q['agreement']) for q in rows),round(time.monotonic()-start,1),flush=True)
    (out/'verification.json').write_text(json.dumps(dict(rows=rows,unique_proposals=len(ids),reused=len(reused),new=len(rows),seconds=time.monotonic()-start),indent=2)+'\n')
def run(folder,refdir,calfile,out,files,workers):
    out.mkdir(exist_ok=True,parents=True);prior=[r for p in files for r in json.loads(p.read_text())['rows']]
    cal=json.loads(calfile.read_text());anchors=[r for r in prior if in_group(r,cal)]
    table=[r for r in csv.DictReader((folder/'pieces.csv').open()) if not int(r['review'])]
    data=propose(table,folder,refdir,calfile,anchors,out)
    print('proposals',len({c['id'] for r in data['records'] for c in r['candidates']}),'seconds',data['seconds'],flush=True)
    verify(data,table,folder,refdir,calfile,out,workers,prior)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','refdir','calfile','out'):p.add_argument(k,type=Path)
    p.add_argument('files',type=Path,nargs='+');p.add_argument('--workers',type=int,default=8)
    a=p.parse_args();run(a.folder,a.refdir,a.calfile,a.out,a.files,a.workers)
