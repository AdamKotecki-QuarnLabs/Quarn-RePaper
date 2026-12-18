"""Blind matched contrasts; control renders measured phase + original opacity only."""
from contrast_s09o import *
from color_s09e import profile
from itertools import combinations
from functools import lru_cache
import copy
PITCH=123.
def phase_error(e,ph):
    a,c,axis,dx,dy=e
    return abs((ph[c]+dy-ph[a]+PITCH/2)%PITCH-PITCH/2)
def control_image(im,phase):
    y=np.arange(len(im));dist=abs((y-phase+PITCH/2)%PITCH-PITCH/2)
    strength=np.exp(-.5*(dist/1.5)**2)
    base=np.array([65,224,255]);line=np.array([60,133,155])
    row=np.round(base+(line-base)*strength[:,None]).clip(0,255).astype(np.uint8)
    out=im.copy();out[:,:,:3]=row[:,None,:]
    return out
def contact_ink(b,e):
    a,c,axis,dx,dy=e
    if axis!='X':return 0
    if dx<0:a,c,dx,dy=c,a,-dx,-dy
    lo=max(0,dy);hi=min(len(b.img[a]),dy+len(b.img[c]))
    if hi-lo<60:return 0
    vals=[]
    for i,rs,side in [(a,np.arange(lo,hi),'r'),(c,np.arange(lo-dy,hi-dy),'l')]:
        im=b.img[i];mask=im[:,:,3]>0;edge=b.g.r[i] if side=='r' else b.g.l[i]
        xx=edge[rs,None]+(np.arange(-19,1) if side=='r' else np.arange(20))
        xx=xx.clip(0,96);pix=im[rs[:,None],xx]
        dark=(pix[:,:,1]<110)&(pix[:,:,2]<160)&mask[rs[:,None],xx]
        vals.append(int(dark.sum()))
    return min(vals)
def candidate_pairs(b,ph,limit=12):
    exclude={39,107,109,154,162,170,81,130,159,179,103,33,51,64,21,1,144,128,188,167,72,36}
    @lru_cache(None)
    def ink(e):return contact_ink(b,e)
    pool=[];stats=dict(roots=0,comparisons=0,equal_axes=0,changed_X=0,both_ink=0,matched_lines=0)
    for k in range(len(b.img)//2):
        if k in exclude:continue
        stats['roots']+=1
        hist=b.greedy(k,3,6);opts=b.expand([r['state'] for r in hist[-1]])[:limit]
        records=[]
        for (ia,a),(ic,c) in combinations(enumerate(opts,1),2):
            stats['comparisons']+=1
            es,fs=edges(b,a),edges(b,c)
            counts=lambda z:tuple(sum(e[2]==ax for e in z) for ax in ('X','Y'))
            if counts(es)!=counts(fs):continue
            stats['equal_axes']+=1
            x,y=set(es)-set(fs),set(fs)-set(es)
            if len(x)!=1 or len(y)!=1 or not all(e[2]=='X' for e in x|y):continue
            stats['changed_X']+=1
            ex,ey=next(iter(x)),next(iter(y))
            ix,iy=ink(ex),ink(ey)
            if min(ix,iy)<8:continue
            stats['both_ink']+=1
            lx,ly=phase_error(ex,ph),phase_error(ey,ph)
            if max(lx,ly)>20 or abs(lx-ly)>5:continue
            stats['matched_lines']+=1
            records.append(dict(seed=k,rank_top=ia,rank_alt=ic,rank=ic,top=a,alt=c,top_X=counts(es)[0],alt_X=counts(fs)[0],top_line=lx,alt_line=ly,top_ink=ix,alt_ink=iy))
        if records:
            pool.append(min(records,key=lambda r:(r['rank_top'],abs(r['top_line']-r['alt_line']),r['rank_alt'])))
    return pool,stats
def prepare(folder,work):
    b=engine(folder);ph=[float(profile(im,PITCH)[1]) for im in b.img]
    pool,stats=candidate_pairs(b,ph)
    rng=np.random.default_rng(2026121811);n=min(16,len(pool));assert n>=4
    cases=[pool[int(i)] for i in sorted(rng.choice(len(pool),n,replace=False))]
    dump(work/'cases.json',cases);dump(work/'eligible.json',dict(stats=stats,eligible=len(pool),pool=pool))
    ctrl=copy.copy(b);ctrl.img=[control_image(im,p) for im,p in zip(b.img,ph)]
    specs=[(i,'main',int(rng.integers(2))) for i in range(n)]
    checks=rng.choice(n,4,replace=False).tolist()
    specs.extend((i,'swap',1-specs[i][2]) for i in checks);specs.extend((i,'same',int(rng.integers(2))) for i in checks)
    rng.shuffle(specs);mapping={}
    for j,(i,mode,rev) in enumerate(specs):
        tag=f'P{j+1:02d}';r=cases[i];a,c=(r['alt'],r['top']) if rev else (r['top'],r['alt'])
        if mode=='same':c=a
        mapping[tag]=dict(case=i,mode=mode,reverse=rev,random_pick='alt' if rng.integers(2) else 'top')
        panel(b,a,c,True,work/'full'/(tag+'.png'));panel(ctrl,a,c,True,work/'masked'/(tag+'.png'))
    dump(work/'mapping.json',mapping);print(stats,'eligible',len(pool),'cases',n)
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
