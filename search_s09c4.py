"""Blind neighbor search from independent, already segmented LA images only."""
from pathlib import Path
import numpy as np
from PIL import Image
import sys,ctypes,hashlib,time,json
from collections import defaultdict,Counter
from scipy.ndimage import gaussian_filter1d

def load(folder):
    groups=[];sizes=defaultdict(list);items={}
    for path in sorted(folder.glob('*.png')):
        label=int(path.stem)
        im=np.asarray(Image.open(path),dtype=np.uint8)
        m=im[:,:,1]
        # Coincident silhouettes in an aligned stack look the same up to reversal.
        found=None
        for g in sizes[m.shape]:
            ref=groups[g][0]
            for flip,v in enumerate((m,m[::-1,::-1])):
                if np.max(np.abs(v.astype('int16')-ref))<=24:
                    found=g,flip;break
            if found:break
        if found is None:
            g=len(groups);flip=0
            groups.append((m,[]));sizes[m.shape].append(g)
        groups[g][1].append((label,flip))
        items[label]=im
    return items,groups

def boundary(mask):
    # Estimate continuous position using only a small neighborhood of a transition.
    pix=mask/255.
    u=(pix>.45).argmax(1)
    v=mask.shape[1]-(pix[:,::-1]>.45).argmax(1)
    missing=(pix.max(1)<=.45)
    loc=np.arange(mask.shape[1])
    mid=(u+v)/2
    a=u+np.sum(((loc>=u[:,None])-pix)*((loc<mid[:,None])&(abs(loc-u[:,None])<=2)),axis=1)
    b=v+np.sum((pix-(loc<v[:,None]))*((loc>=mid[:,None])&(abs(loc-v[:,None])<=2)),axis=1)
    for x in (a,b):
        if missing.any() and not missing.all():
            x[missing]=np.interp(np.where(missing)[0],np.where(~missing)[0],x[~missing])
    return a,b

def shape(groups,lib,axis=0):
    masks=[(m if not axis else m.T) for m,_ in groups]
    sizes=np.array([len(m) for m in masks for _ in range(2)],'i')
    n=len(sizes);w=max(sizes)
    a=np.zeros((n,w),'f');b=a.copy()
    for g,m in enumerate(masks):
        l,r=boundary(m);h=len(r)
        a[2*g,:h]=r;b[2*g,:h]=l
        a[2*g+1,:h]=m.shape[1]-l[::-1];b[2*g+1,:h]=m.shape[1]-r[::-1]
    result=np.empty((n,n,4),'f')
    f=ctypes.CDLL(str(lib.resolve())).match
    f.restype=None
    ptr=lambda v:ctypes.c_void_p(v.ctypes.data)
    trim=max(2,round(w*.036)) if not axis else 3
    f(n,int(w),ptr(a),ptr(b),ptr(sizes),round(w*(.31 if not axis else .68)),trim,
      ctypes.c_float(.14 if not axis else .20),ptr(result))
    return result

def geometry(groups,lib):
    # Store each match once, using its equivalent from the opposite direction.
    a=shape(groups,lib);b=shape(groups,lib,1)
    sizes=np.array([m.shape for m,_ in groups for _ in range(2)])
    h,w=np.median(sizes,axis=0)
    native=all(not np.any((m>0)&(m<255)) for m,_ in groups)
    edges={}
    def insert(axis,i,j,x,y,err):
        if i//2==j//2:return
        if j<i:
            y+=int(sizes[j,0]-sizes[i,0]);x+=int(sizes[j,1]-sizes[i,1])
            i,j=j^1,i^1
        key=(axis,i,j)
        if key not in edges or err<edges[key][2]:
            edges[key]=float(x),float(y),float(err)
    # A long side can have multiple disjoint contacts. Select a non-overlapping set.
    for i,arr in enumerate(a):
        l,r=boundary(groups[i//2][0])
        v=r if i%2==0 else l[::-1]
        height=len(v)
        if np.std(v[int(.12*height):int(.88*height)])<.065:continue
        loss=arr[:,0]*(np.maximum(1,.48*h/np.maximum(arr[:,3],1))**1.25)
        occ=np.zeros(height,bool)
        for j in np.argsort(loss)[:12]:
            if loss[j]>(.0016 if native else .024):break
            if j//2==i//2:continue
            err,x,y,length=arr[j]
            if x<0 or x>sizes[i,1]:continue
            start=max(0,int(y));end=start+int(length)
            if (end-start)<.11*h or occ[start:end].mean()>.26:continue
            occ[start:end]=True
            insert(0,i,int(j),x,y,loss[j])
    # Infer vertical contacts by following the two lateral contacts of a common piece.
    flank=defaultdict(list)
    for (_,i,j),(x,y,cost) in edges.items():
        flank[i].append((j,x,y,cost))
        flank[j^1].append((i^1,x+sizes[j,1]-sizes[i,1],y+sizes[j,0]-sizes[i,0],cost))
    triangles=defaultdict(list)
    for vals in flank.values():
        for i,x,y,e in vals:
            for j,u,v,f in vals:
                if i//2==j//2 or v<=y:continue
                dx=u-x;dy=v-y
                if abs(dx)>w*.28 or abs(dy-sizes[i,0])>w*.65:continue
                triangles[i,j].append((dx,dy,e+f))
                triangles[j^1,i^1].append((dx+sizes[j,1]-sizes[i,1],dy+sizes[j,0]-sizes[i,0],e+f))
    for i,arr in enumerate(b):
        best=None
        for j in range(len(arr)):
            if j//2==i//2:continue
            links=triangles.get((i,j))
            err,y,x,length=arr[j]
            if links:
                dx,dy,_=min(links,key=lambda a:a[-1])
                if abs(dx-x)>1.65 or abs(dy-y)>1.65 or err>=.19:x,y=dx,dy
                cost=.00001+min(t[-1] for t in links)*.25
            elif (err<(.004 if native else .034) and length>=.75*min(sizes[i,1],sizes[j,1])
                  and abs(x)<.23*w and y>sizes[i,0]-.65*w):
                cost=.025+err
            else:continue
            if best is None or cost<best[0]:best=(cost,int(j),x,y)
        if best is not None:
            e,j,x,y=best
            insert(1,i,j,x,y,e)
    return edges,native

def edge_pixels(items,groups,i,axis,high):
    members=groups[i//2][1]
    a=np.stack([items[k][::-1,::-1] if flip^(i%2) else items[k] for k,flip in members])
    if axis:a=a.transpose(0,2,1,3)
    if high:a=a[:,:,::-1,:]
    u=a[:,:,:,1].astype(float)/255
    # Position of the first pixel at least 37% covered by paper.
    col=(u>.37).argmax(-1)
    y,x=np.indices(col.shape)
    k=a.shape[2]-1
    def layer(c):
        return np.maximum(0,(246.-a[y,x,c,0])/246.)*(u[y,x,c]>.37)
    return layer(col),layer(np.minimum(col+1,k))

def intensity(items,groups,i,j,x,y,axis,native):
    a,a2=edge_pixels(items,groups,i,axis,True)
    b,b2=edge_pixels(items,groups,j,axis,False)
    shift=int(round(x if axis else y))
    start=max(0,shift);end=min(a.shape[1],b.shape[1]+shift)
    cut=min(4,(end-start)//10)
    l=slice(start+cut,end-cut);r=slice(start+cut-shift,end-cut-shift)
    a=a[:,l];a2=a2[:,l];b=b[:,r];b2=b2[:,r]
    if not native:
        a=gaussian_filter1d(.85*a+.15*a2,.58,axis=1)
        b=gaussian_filter1d(.85*b+.15*b2,.58,axis=1)
    aa=a[:,None,:];bb=b[None,:,:]
    common=np.minimum(aa,bb).sum(-1)
    gap=np.abs(aa-bb).sum(-1)
    # Reward a shared signal. Unprinted contacts retain an equal, neutral score.
    c=(common-1.6*gap)/np.sqrt(2+common+gap)
    return c

def label(k,groups):
    return [t[0] for t in groups[k//2][1]]

def predict(items,groups,edges,native):
    pair={};neigh=defaultdict(set)
    for (axis,i,j),(x,y,err) in edges.items():
        a,b=i//2,j//2
        score=intensity(items,groups,i,j,x,y,axis,native)
        if (a,b) not in pair:
            pair[a,b]=score;pair[b,a]=score.T
            neigh[a].add(b);neigh[b].add(a)
    results=defaultdict(list)
    for (axis,i,j),(x,y,err) in edges.items():
        a,b=i//2,j//2
        score=pair[a,b]
        # A third piece can provide evidence of page identity, even at a blank seam.
        indirect=np.zeros_like(score)
        for m in neigh[a]&neigh[b]:
            hop=np.minimum(pair[a,m][:,:,None],pair[m,b][None,:,:]).max(axis=1)
            indirect+=np.maximum(0,hop)
        S=score+.64*indirect
        for forward in (True,False):
            first,second,dx,dy,values=(i,j,x,y,S) if forward else (j,i,-x,-y,S.T)
            ah,aw=groups[first//2][0].shape
            bh,bw=groups[second//2][0].shape
            for row,(k,f) in enumerate(groups[first//2][1]):
                rev=f^(first%2)
                side=('RL' if axis==0 else 'BT')[int(not forward)^rev]
                xp,yp=(dx,dy) if not rev else (aw-dx-bw,ah-dy-bh)
                for col,(t,g) in enumerate(groups[second//2][1]):
                    rot=rev^g^(second%2)
                    results[k].append((round(float(values[row,col]),5),t,side,rot,round(xp,3),round(yp,3)))
    return results

def write(results,n,filename):
    # Hash-based tie break. Slots sharing a rank are also recorded for strict scoring.
    import csv
    with open(filename,'w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['id','candidate','side','turn','dx','dy','score','rank','last','side_rank','side_last'])
        for k in range(1,n+1):
            values=sorted(results[k],key=lambda t:(-t[0],hashlib.sha256(f'{k}/{t[1]}'.encode()).digest()))
            def ranks(side):
                d={}
                for v in values:
                    if side and side!=v[2]:continue
                    d.setdefault(v[1],v[0])
                counts=Counter(d.values())
                last={};pos=0
                for score,cnt in counts.items():
                    pos+=cnt;last[score]=pos
                return {k:(q,last[s]) for q,(k,s) in enumerate(d.items(),1)}
            allr=ranks(None);done=set();whole=set()
            sides={s:ranks(s) for s in 'RLBT'}
            for val,t,s,r,x,y in values:
                if (s,t) in done:continue
                done.add((s,t))
                q,z=sides[s][t];u,v=allr[t] if t not in whole else (0,0)
                whole.add(t)
                if q<=5 or 0<u<=5:
                    out.writerow([k,t,s,r,x,y,val,u,v,q,z])

def run(folder,lib,dest):
    items,groups=load(folder)
    edges,native=geometry(groups,lib)
    print('tiles, shapes, contacts',len(items),len(groups),Counter(e[0] for e in edges),flush=True)
    results=predict(items,groups,edges,native)
    write(results,len(items),dest)
    print(dest,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
