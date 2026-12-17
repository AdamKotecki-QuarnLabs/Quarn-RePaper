"""RePaper S09. Single ownership on a pixel grid, with separate physical and optical effects."""
from pathlib import Path
import argparse, csv, hashlib, json, os
import cv2 as cv
import numpy as np
from scipy.ndimage import find_objects
from PIL import Image,ImageOps

CONFIG=Path(__file__).parent/'docs/S09/fit.json'
FIT=json.loads(CONFIG.read_text())
# Values in mm. DARPA length is bounding height, not pitch. Allow for both tips.
PROFILES={'d2':(FIT['d2_width'],None),'cross38':(4.,38.),'micro12':(2.,12.),
          'darpa':(FIT['width'][2],FIT['length'][2]-FIT['tip_span'][2]*1.15)}

def sample(rng,key):
    return float(np.interp(rng.random(),[.1,.25,.5,.75,.9],FIT[key]))

def wave(rng,n,period):
    x=np.arange(n)/period
    return np.interp(x,np.arange(int(x[-1])+2),rng.normal(size=int(x[-1])+2))

def partition(shape,profile,dpi,seed,straight=False,angle=0.):
    """Integer label of every original pixel. Only one boundary per adjacent pair."""
    if not 75<=dpi<=1200 or not -3<=angle<=3:
        raise ValueError('dpi 75..1200, feed angle -3..3 degrees')
    h,w=shape
    if min(h,w)<1:
        raise ValueError('empty page')
    rng=np.random.default_rng(seed)
    scale=dpi/25.4
    width,length=PROFILES[profile]
    pitch=width*scale
    y=np.arange(h)
    drift=(y-h/2)*np.tan(np.deg2rad(angle))
    slack=np.max(abs(drift))+pitch
    base=-slack-rng.uniform(0,pitch)
    prev=np.zeros(h,int)
    labels=np.zeros(shape,np.int32)
    count=0
    phase=rng.random()
    col=0
    while prev.min()<w:
        col+=1
        raw=sample(rng,'width')*scale if profile=='darpa' and not straight else pitch
        base+=raw
        dx=0.
        if not straight:
            if profile=='darpa':
                amplitude=sample(rng,'side_rms')*scale
            else:
                amplitude=min(.07*scale,.035*pitch)
            z=wave(rng,h,scale*4)+.32*wave(rng,h,scale*.35)+.12*rng.normal(size=h)
            dx=np.clip((z-z.mean())/max(.35,z.std())*amplitude,-pitch*.18,pitch*.18)
        curr=np.clip(np.rint(base+drift+dx),0,w).astype(int)
        if np.any(curr<prev):
            raise ValueError('blade collision')
        lo,hi=prev.min(),curr.max()
        if hi>lo and (curr>prev).any():
            xx=np.arange(lo,hi)
            mask=(xx>=prev[:,None])&(xx<curr[:,None])
            tile=labels[:,lo:hi]
            if length is None:
                count+=1
                tile[mask]=count
            else:
                step=length*scale
                end=step*((phase+.5*(col%2))%1)-step
                center=base-raw/2
                top=np.zeros(len(xx),int)
                while top.min()<h:
                    step_i=step
                    shape_y=0
                    if not straight:
                        if profile=='darpa':
                            step_i+=(sample(rng,'length')-FIT['length'][2])*scale
                            amp=sample(rng,'tip_span')*scale
                        else:
                            amp=.15*pitch
                        t=(xx-center)/pitch
                        # Alternating hooked ends and tilted crosscuts. The same cut
                        # delimits the bottom above and the top below.
                        if rng.random()<.65:
                            u=abs(t-rng.uniform(-.17,.17))
                        else:
                            u=t
                        core=abs(t)<.41
                        q=np.ptp(np.percentile(u[core],[5,95])) if core.sum()>2 else .5
                        shape_y=rng.choice([-1,1])*amp*(u-np.mean(u))/max(q,.21)
                        shape_y+=.025*pitch*wave(rng,len(t),max(1,.08*pitch))
                        shape_y+=((xx-center)*np.tan(np.deg2rad(angle)))*-1
                        shape_y=np.clip(shape_y,-.19*step,.19*step)
                    end+=step_i
                    bottom=np.clip(np.rint(np.zeros_like(top)+end+shape_y),0,h).astype(int)
                    i,j=top.min(),bottom.max()
                    if j>i:
                        rows=y[i:j,None]
                        valid=mask[i:j]&(rows>=top)&(rows<bottom)
                        if valid.any():
                            count+=1
                            tile[i:j][valid]=count
                    top=bottom
        prev=curr
    if labels.min()!=1:
        raise ValueError('unassigned paper')
    # Split isolated edge slivers into actual components.
    for k,sl in enumerate(find_objects(labels),1):
        block=labels[sl]
        n,components=cv.connectedComponents((block==k).astype('uint8'),connectivity=8)
        for j in range(2,n):
            count+=1
            block[components==j]=count
    return labels

def pieces(labels):
    for k,(sy,sx) in enumerate(find_objects(labels),1):
        yield k,sx.start,sy.start,labels[sy,sx]==k

def contacts(labels):
    """Unit grid contacts, not diagonal proximity. One edge can have multiple neighbours."""
    for axis,a,b in [('x',labels[:,:-1],labels[:,1:]),('y',labels[:-1],labels[1:])]:
        mask=(a!=b)&(a>0)&(b>0)
        pairs=np.stack((a[mask],b[mask]),axis=1)
        p,n=np.unique(pairs,axis=0,return_counts=True)
        for (u,v),size in zip(p,n):
            yield axis,int(u),int(v),int(size)

def optical(rgb,m,rng):
    # Effective scanner blur on a light backing, then sensor noise.
    sheet=np.where(m[:,:,None],rgb,235).astype(np.uint8)
    img=cv.GaussianBlur(sheet,(3,3),.65,borderType=cv.BORDER_REPLICATE)
    return np.clip(img.astype(float)+rng.normal(0,2,m.shape+(1,)),0,255).astype('uint8')

def write_png(path,arr):
    Image.fromarray(arr).save(path,compress_level=2)

def export(rgb,out,profile='darpa',dpi=300,seed=42,straight=False,angle=0.,
           chip=0.,missing=0.,scan=False):
    if not 0<=chip<=1 or not 0<=missing<=1:
        raise ValueError('fractions must be in [0,1]')
    labels=partition(rgb.shape[:2],profile,dpi,seed,straight,angle)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    obs=out/'input'
    key=out/'private'
    obs.mkdir()
    key.mkdir()
    streams=[np.random.default_rng(x) for x in np.random.SeedSequence(seed).spawn(4)]
    naming,loss,noise,rot=streams
    indices=naming.permutation(np.arange(1,labels.max()+1)).tolist()
    ids={k:naming.bytes(12).hex() for k in indices}
    info={}
    status=np.zeros_like(labels,dtype='uint8')
    # Write in shuffled order to avoid creating a timestamp or inode ordering signal.
    parts=list(pieces(labels))
    for index in indices:
        k,x,y,m=parts[index-1]
        h,w=m.shape
        sl=np.s_[y:y+h,x:x+w]
        code=ids[k]
        turns=int(rot.integers(4))
        keep=m.copy()
        if loss.random()<missing:
            status[sl][m]=2
            keep[:]=False
        elif chip>0:
            # Remove individual pixels only along INTERNAL cuts.
            y0,x0=max(0,y-1),max(0,x-1)
            larger=labels[y0:y+h+1,x0:x+w+1]
            interior=cv.erode((larger==k).astype('uint8'),np.ones((3,3),'uint8'),
                              borderType=cv.BORDER_REPLICATE)
            border=m&~interior[y-y0:y-y0+h,x-x0:x-x0+w].astype(bool)
            gone=border&(loss.random(m.shape)<chip)
            status[sl][gone]=1
            keep[gone]=False
        item=dict(id=code,x=x,y=y,w=w,h=h,ccw90=turns,original_area=int(m.sum()),visible=int(keep.sum()))
        info[k]=item
        if keep.any():
            image=optical(rgb[sl],keep,noise) if scan else rgb[sl]
            rgba=np.dstack((np.where(keep[:,:,None],image,0),keep.astype('uint8')*255))
            write_png(key/(code+'.png'),np.rot90(rgba,turns))
    # File creation/iteration in the observed folder is independent of page order.
    for k in indices:
        f=key/(ids[k]+'.png')
        if f.exists():
            os.utime(f,(946684800,946684800))
            f.rename(obs/f.name)
    np.save(key/'owners.npy',labels,allow_pickle=False)
    write_png(key/'status.png',status)
    write_png(key/'source.png',rgb)
    audit=dict(synthetic=True,profile=profile,dpi=dpi,seed=seed,straight=straight,angle=angle,
               chip=chip,missing=missing,scan=scan,shape=list(rgb.shape),
               sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),
               parts=[info[k] for k in range(1,len(info)+1)])
    (key/'key.json').write_text(json.dumps(audit,indent=1)+'\n')
    with (key/'contacts.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['state','axis','from','to','pixels'])
        for state,data in [('original',labels),('visible',np.where(status==0,labels,0))]:
            for axis,a,b,n in contacts(data):
                writer.writerow([state,axis,ids[a],ids[b],n])
    return verify_output(out)

def verify_output(out):
    root=Path(out)
    key=root/'private'
    data=json.loads((key/'key.json').read_text())
    source=np.asarray(Image.open(key/'source.png'))
    labels=np.load(key/'owners.npy',allow_pickle=False)
    status=np.asarray(Image.open(key/'status.png'))
    if hashlib.sha256(source.tobytes()).hexdigest()!=data['sha256']:
        raise ValueError('source changed')
    if not np.isin(status,[0,1,2]).all() or labels.min()<1 or labels.max()!=len(data['parts']):
        raise ValueError('invalid map')
    if (not data['missing'] and (status==2).any()) or (not data['chip'] and (status==1).any()):
        raise ValueError('unexpected damage')
    seen=np.zeros_like(labels,bool)
    canvas=np.zeros_like(source)
    files=set((root/'input').iterdir())
    areas=np.bincount(labels.ravel())
    for k,item in enumerate(data['parts'],1):
        if item['original_area']!=areas[k]:
            raise ValueError('area')
        if not item['visible']:
            continue
        path=root/'input'/(item['id']+'.png')
        files.remove(path)
        v=np.rot90(np.asarray(Image.open(path)),-item['ccw90'])
        x,y=item['x'],item['y']
        sl=np.s_[y:y+item['h'],x:x+item['w']]
        m=v[:,:,3]==255
        if (m.sum()!=item['visible'] or seen[sl][m].any() or (labels[sl][m]!=k).any()
                or v[~m].any()):
            raise ValueError('overlap, hidden RGB or wrong position')
        seen[sl][m]=True
        canvas[sl][m]=v[m,:3]
    if files or not np.array_equal(seen,status==0):
        raise ValueError('coverage')
    diff=int((seen&np.any(canvas!=source,axis=2)).sum())
    if not data['scan'] and diff:
        raise ValueError('pixel mismatch')
    return dict(pieces=len(data['parts']),visible_pieces=sum(bool(a['visible']) for a in data['parts']),
                pixels=int(labels.size),visible=int(seen.sum()),chips=int((status==1).sum()),
                missing=int((status==2).sum()),changed_visible=diff)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('page',type=Path)
    p.add_argument('out',type=Path,help='new directory')
    p.add_argument('--profile',choices=PROFILES,default='darpa')
    p.add_argument('--dpi',type=int,required=True)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--angle',type=float,default=0.)
    p.add_argument('--chip',type=float,default=0.)
    p.add_argument('--missing',type=float,default=0.)
    p.add_argument('--scan',action='store_true')
    p.add_argument('--straight',action='store_true')
    a=vars(p.parse_args())
    with Image.open(a.pop('page')) as page:
        image=np.array(ImageOps.exif_transpose(page).convert('RGB'))
    print(json.dumps(export(image,**a),indent=2))
