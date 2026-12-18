"""One blind semantic feedback loop, with matched unguided operators and page split probe."""
import argparse,csv,json,random,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.linalg import eigh

def read(path):return list(csv.DictReader(open(path)))
def matrices(ids,pred):
    n=len(ids);ix={k:i for i,k in enumerate(ids)}
    ranks={d:np.full((n+1,n+1),13,dtype=int) for d in ('RIGHT','LEFT','UP','DOWN')};accepted=set()
    for r in pred:
        i,j=ix[r['from_id']],ix[r['to_id']];d=r['direction'];ranks[d][i,j]=int(r['rank'])
        if r['accepted']=='1':accepted.add((i,d,j))
    def mat(d,op):
        a,b=ranks[d],ranks[op].T
        v=3*(np.where(a<=12,1/np.sqrt(a),0)+np.where(b<=12,1/np.sqrt(b),0))
        for i,dd,j in accepted:
            if dd==d:v[i,j]+=4
        v[n,:]=v[:,n]=0;return v
    return mat('RIGHT','LEFT'),mat('DOWN','UP')

def objective(b,H,V):return float(H[b[:,:,:-1],b[:,:,1:]].sum()+V[b[:,:-1,:],b[:,1:,:]].sum())
def canonical(b):
    if len(b)==2 and tuple(b[1].flat)<tuple(b[0].flat):return b[::-1].copy()
    return b.copy()
def valid(b,n):
    assert sorted(x for x in b.flat if x!=n)==list(range(n))
    assert all((p!=n).sum()==n//len(b) for p in b)

def apply(b,op,n):
    c=b.copy();p=int(op['page'])-1
    if not 0<=p<len(c):raise ValueError('page')
    kind=op['kind'];i=int(op.get('index',1))-1;j=int(op.get('other',1))-1;s=int(op.get('shift',1))
    if kind in ('row_shift','col_shift','row_swap','col_swap','row_block_shift','col_block_shift','cross_row','cross_col') and not 0<=i<6:raise ValueError('index')
    if kind=='row_shift':c[p,i]=np.roll(c[p,i],s)
    elif kind=='col_shift':c[p,:,i]=np.roll(c[p,:,i],s)
    elif kind=='row_swap' and 0<=j<6:c[p,[i,j]]=c[p,[j,i]]
    elif kind=='col_swap' and 0<=j<6:c[p,:, [i,j]]=c[p,:, [j,i]]
    elif kind=='row_block_shift' and 0<=j<6:c[p,min(i,j):max(i,j)+1,:]=np.roll(c[p,min(i,j):max(i,j)+1,:],s,axis=1)
    elif kind=='col_block_shift' and 0<=j<6:c[p,:,min(i,j):max(i,j)+1]=np.roll(c[p,:,min(i,j):max(i,j)+1],s,axis=0)
    elif kind=='cross_row' and len(c)==2 and 0<=j<6:
        if sum(c[p,i]==n)!=sum(c[1-p,j]==n):return b.copy()
        temp=c[p,i].copy();c[p,i]=c[1-p,j];c[1-p,j]=temp
    elif kind=='cross_col' and len(c)==2 and 0<=j<6:
        if sum(c[p,:,i]==n)!=sum(c[1-p,:,j]==n):return b.copy()
        temp=c[p,:,i].copy();c[p,:,i]=c[1-p,:,j];c[1-p,:,j]=temp
    else:raise ValueError(kind)
    valid(c,n);return c

def random_op(kind,npages,rng):
    i,j=rng.sample(range(1,7),2)
    return dict(kind=kind,page=rng.randrange(1,npages+1),index=i,other=j,shift=rng.choice([-3,-2,-1,1,2,3]))

def render(boards,ids,inv,ori,root,path):
    ix={r['id']:r for r in inv};n=len(ids)
    for k,b in enumerate(boards,1):
        im=Image.new('RGB',(1080,1440),'#e5e7eb');d=ImageDraw.Draw(im)
        for yi,row in enumerate(b):
            for xi,i in enumerate(row):
                if i==n:
                    d.rectangle((xi*180,yi*240,(xi+1)*180-1,(yi+1)*240-1),fill='#b9c9dc');continue
                ident=ids[i];r=ix[ident]
                a=np.array(Image.open(root/r['image']).convert('RGB'));m=np.array(Image.open(root/r['mask']).convert('L'));a[m<128]=0
                a=Image.fromarray(a)
                if ori[ident]:a=a.rotate(180)
                im.paste(a.resize((180,240)),(xi*180,yi*240))
        im.save(path.with_name(path.name+f'_p{k}.png'))

def split_probe(ids,H,V,ocr):
    # Unsupervised balanced spectral partition. OCR character ngrams, not a document label.
    n=len(ids);g=H[:n,:n]+H[:n,:n].T+V[:n,:n]+V[:n,:n].T
    # Graph sparsity: retain the strongest eight links per node.
    keep=np.zeros_like(g,dtype=bool)
    for i in range(n):keep[i,np.argsort(g[i])[-8:]]=True
    g=np.where(keep|keep.T,g,0);np.fill_diagonal(g,0)
    txt=[ocr[i] for i in ids]
    try:
        x=TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2).fit_transform(txt)
        sim=(x@x.T).toarray();np.fill_diagonal(sim,0)
    except ValueError:sim=np.zeros_like(g)
    # Normalize max graph affinity; lexical similarities only supplement evidence.
    a=g/max(g.max(),1)+0.4*sim
    d=np.diag(a.sum(axis=1));_,v=eigh(d-a);order=np.argsort(v[:,1]);return [[ids[i] for i in order[:n//2]],[ids[i] for i in order[n//2:]]]

def run(inventory,pred,ocr,layouts,feedback,mapping,out,seed=6105):
    inv=read(inventory);pred=read(pred);oc=read(ocr);ori={r['id']:int(r['ori']) for r in oc};txt={r['id']:r['text'+r['ori']] for r in oc}
    inputs=json.loads(Path(layouts).read_text());fb=json.loads(Path(feedback).read_text());mp=json.loads(Path(mapping).read_text())
    out=Path(out);out.mkdir(exist_ok=False,parents=True);rng=random.Random(seed)
    result=[];trace=[];split={}
    for g in 'ABC':
        rs=[r for r in inv if r['group']==g];ids=[r['id'] for r in rs];ix={k:i for i,k in enumerate(ids)};n=len(ids)
        H,V=matrices(ids,[r for r in pred if r['group']==g])
        parents={a['rank']:np.array([[[n if i is None else ix[i] for i in row] for row in b]for b in a['boards']]) for a in inputs if a['group']==g and a['arm']==3}
        selection=fb[g]['choice'];chosen=mp[g].get(selection,1);parent=parents[chosen]
        hints=fb[g].get('operations',[]) if selection!='NONE' else []
        # Validate before generating any control. Same operator family and parent in both arms.
        kinds=('row_shift','col_shift','row_swap','col_swap','row_block_shift','col_block_shift')+(('cross_row','cross_col') if g=='C' else ())
        accepted=[]
        for op in hints:
            try:
                assert op['kind'] in kinds
                apply(parent,op,n);accepted.append(op)
            except (ValueError,TypeError,KeyError,AssertionError):continue
        accepted=accepted[:12]
        # Exactly 12 candidates per arm per cycle; shared starting parent, same move-type distribution.
        for arm in [4,5]:
            rng=random.Random(seed+ord(g))
            beam=[canonical(parent)];direct=None
            for cycle in range(2):
                pool=list(beam)
                for k in range(12):
                    # Same operator schedule; guided arm uses concrete suggested parameters, not ground truth.
                    op=accepted[k%len(accepted)] if accepted else dict(kind=kinds[k%len(kinds)],page=1,index=1,other=2,shift=1)
                    rnd=random_op(op['kind'],len(parent),rng)
                    if accepted and cycle==0 and k==11:
                        child=parent.copy();used=[]
                        for h in accepted:
                            r=random_op(h['kind'],len(parent),rng)
                            use=h if arm==5 else r;child=apply(child,use,n);used.append(use)
                        use=used
                    else:
                        base=parent if cycle==0 else beam[k%len(beam)]
                        use=op if arm==5 and accepted and cycle==0 and k<len(accepted) else rnd
                        if arm==5 and accepted and cycle==0 and len(accepted)<=k<11:
                            use=dict(rnd);use['index']=op['index'];use['page']=op['page']
                        child=apply(base,use,n)
                    child=canonical(child);pool.append(child)
                    if accepted and cycle==0 and k==11:direct=child.copy()
                    trace.append(dict(group=g,arm=arm,cycle=cycle,trial=k,op=use,objective=objective(child,H,V)))
                unique={tuple(c.flat):c for c in pool}
                beam=sorted(unique.values(),key=lambda x:(-objective(x,H,V),tuple(x.flat)))[:3]
                # Preserve the explicit composite (or matched random composite) so geometry cannot silently discard it.
                if direct is not None and not any(np.array_equal(direct,c) for c in beam):
                    beam=beam[:2]+[direct]
            for r,b in enumerate(beam,1):
                valid(b,n)
                boards=[[[None if i==n else ids[i] for i in row] for row in page] for page in b]
                result.append(dict(group=g,arm=arm,rank=r,objective=objective(b,H,V),boards=boards))
                render(b,ids,rs,ori,Path(inventory).parent,out/f'{g}_w{arm}_r{r}')
        if g=='C':split[g]=split_probe(ids,H,V,txt)
    (out/'layouts.json').write_text(json.dumps(result,indent=2));(out/'trace.json').write_text(json.dumps(trace,indent=2));(out/'split.json').write_text(json.dumps(split,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','layouts','feedback','mapping','out']:p.add_argument(k)
    a=p.parse_args();run(**vars(a))
