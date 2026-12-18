"""Common candidate pool, boundary and full-page OCR proxies, matched top3 selection."""
import argparse,json,random,itertools,subprocess,io,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.stats import rankdata
from global_s10h import load_board,record
from local_s10f import group_inputs,tile_images
from feedback_s10e import objective,render

def margins(im):
    a=np.asarray(im.convert('L'));ink=(a<128)&(a>4)
    # Black seam/mask pixels are not text; ignore 3 px at the crop boundary.
    ink=ink[3:-3,3:-3];h,w=ink.shape
    rows=np.flatnonzero(ink.sum(axis=1)>=3);cols=np.flatnonzero(ink.sum(axis=0)>=3)
    if len(rows)<3 or len(cols)<3:return np.zeros(4)
    l=np.array([np.flatnonzero(ink[y])[0] for y in rows])/w
    r=np.array([w-1-np.flatnonzero(ink[y])[-1] for y in rows])/w
    # Robust line end distances plus consistency of starts.
    return np.array([np.median(l),np.median(r),rows[0]/h,(h-1-rows[-1])/h])
def feature_matrix(tiles,n):
    x=np.array([margins(tiles[i]) for i in range(n)])
    ranks=np.stack([rankdata(x[:,j],method='average')/n for j in range(4)],axis=1)
    return np.vstack([ranks,np.full(4,.5)])
def boundary(board,F):
    # Average evidence over all outer slots; missing pieces neutral, not rewarded.
    return float((F[board[:,:,0],0].sum()+F[board[:,:,-1],1].sum()+F[board[:,0,:],2].sum()+F[board[:,-1,:],3].sum())/(24*len(board)))
def geometry(board,H,V):return objective(board,H,V)
def canonical(b):
    return b[::-1].copy() if len(b)==2 and tuple(b[1].flat)<tuple(b[0].flat) else b.copy()
def distinct(boards):
    return list({tuple(z.flat):z for z in map(canonical,boards)}.values())
def rotations(p,H,V,F):
    opts=[np.roll(np.roll(p,r,axis=0),c,axis=1) for r in range(6) for c in range(6)]
    vals=[(geometry(z[None,:,:],H,V),boundary(z[None,:,:],F),k) for k,z in enumerate(opts)]
    # For 2 pages retain top2 per metric plus original, then cross product.
    sel=[0]+[v[2] for v in sorted(vals,key=lambda x:(-x[0],x[2]))[:3]]+[v[2] for v in sorted(vals,key=lambda x:(-x[1],x[2]))[:3]]
    return [opts[i] for i in dict.fromkeys(sel)]
def pool(parents,H,V,F):
    out=[]
    for b in parents:
        if len(b)==1:out.extend(np.roll(np.roll(b,r,axis=1),c,axis=2) for r in range(6) for c in range(6))
        else:
            pp=[rotations(p,H,V,F) for p in b]
            out.extend(np.stack(z) for z in itertools.product(*pp))
    return distinct(out)
def rank01(a):
    return rankdata(np.asarray(a),method='average')/len(a)
def shortlist(boards,parent,H,V,F,limit=12):
    gs=np.array([geometry(b,H,V) for b in boards]);bs=np.array([boundary(b,F) for b in boards])
    gr,br=rank01(gs),rank01(bs)
    # Same frozen broad pool for both matched retention arms. Include parent and geometry top3.
    pi=next(i for i,b in enumerate(boards) if np.array_equal(canonical(parent),b))
    picks=[pi]
    for indices,count in [(np.argsort(-gs,kind='stable'),4),(np.argsort(-(.55*gr+.45*br),kind='stable'),4),(np.argsort(-bs,kind='stable'),3)]:
        new=0
        for i in indices:
            if int(i) not in picks:
                picks.append(int(i));new+=1
            if new>=count or len(picks)>=limit:break
        if len(picks)>=limit:break
    return picks,gs,bs
def image_board(b,tiles):
    pages=[]
    for p in b:
        im=Image.new('RGB',(1080,1440),'white')
        for y,row in enumerate(p):
            for x,i in enumerate(row):
                tile=tiles[int(i)]
                # OCR sees white in holes, not an artificial grey block.
                if int(i)==max(tiles):continue
                im.paste(tile,(x*180,y*240))
        pages.append(im)
    return pages
def ocr_score(b,tiles):
    mass=0.;chars=0;words=0;lines=0
    for im in image_board(b,tiles):
        buf=io.BytesIO();im.save(buf,format='PNG');ret=subprocess.run(['tesseract','stdin','stdout','--psm','6','tsv'],input=buf.getvalue(),capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'},check=True)
        for l in ret.stdout.decode(errors='replace').splitlines()[1:]:
            q=l.split('\t')
            if len(q)==12 and q[0]=='5' and q[11].strip():
                c=max(0,float(q[10]));s=sum(ch.isalnum() for ch in q[11]);mass+=c*s/100;chars+=s;words+=1
            if len(q)==12 and q[0]=='4':lines+=1
    return dict(ocr=mass,characters=chars,words=words,lines=lines)
def retain(sc):
    g=rank01([x['geometry'] for x in sc]);b=rank01([x['boundary'] for x in sc]);o=rank01([x['ocr'] for x in sc])
    geom=list(map(int,np.argsort(-g,kind='stable')[:3]));multi=[]
    for v in [g,.55*g+.45*b,.4*g+.25*b+.35*o]:
        for i in np.argsort(-v,kind='stable'):
            if int(i) not in multi:multi.append(int(i));break
    return geom,multi
def run(inventory,pred,ocr,initial,candidates,out,private):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);private=Path(private);private.mkdir(exist_ok=True,parents=True)
    for arm in ['geometry','multi']:(out/arm).mkdir()
    data=json.loads(Path(initial).read_text());m=json.loads(Path(candidates).read_text());res={};full=[];scores={};ret=[]
    for g in 'ABC':
        inv,ids,ori,H,V,parent,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
        tiles=tile_images(inv,ori,Path(inventory).parent);F=feature_matrix(tiles,n)
        parents=[parent]+[load_board(l,ids) for l in data if l['group']==g and l['arm']==3]+[load_board(l,ids) for l in m[g].values()]
        boards=pool(parents,H,V,F);picks,gs,bs=shortlist(boards,parent,H,V,F)
        full.extend(record(g,50,i+1,z,ids,H,V) for i,z in enumerate(boards))
        short=[boards[i] for i in picks]
        with ThreadPoolExecutor(max_workers=6) as ex:ocrres=list(ex.map(lambda z:ocr_score(z,tiles),short))
        sc=[dict(pool_index=i+1,geometry=float(gs[i]),boundary=float(bs[i]),**ocrres[j]) for j,i in enumerate(picks)]
        scores[g]=dict(pool_count=len(boards),shortlist=sc)
        geom,multi=retain(sc);res[g]={}
        for arm,ii,num in [('geometry',geom,52),('multi',multi,53)]:
            labels=list('UVW');random.Random(61264+ord(g)+num).shuffle(labels);res[g][arm]={}
            for k,(i,lab) in enumerate(zip(ii,labels)):
                z=short[i];l=dict(record(g,num,k+1,z,ids,H,V),**{'score_index':i+1,'pool_index':picks[i]+1})
                res[g][arm][lab]=l;ret.append(l)
                render(z,ids,inv,ori,Path(inventory).parent,out/arm/f'{g}_{lab}')
        ret.extend(record(g,51,k+1,z,ids,H,V) for k,z in enumerate(short))
    (private/'full.json').write_text(json.dumps(full,separators=(',',':')));(private/'retained.json').write_text(json.dumps(ret,indent=2));(private/'map.json').write_text(json.dumps(res,indent=2));(private/'scores.json').write_text(json.dumps(scores,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','initial','candidates','out','private']:p.add_argument(k)
    run(**vars(p.parse_args()))
