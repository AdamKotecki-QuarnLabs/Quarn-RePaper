"""Globally consistent six-piece hypotheses, frozen before partial-key evaluation."""
import argparse,csv,random
from pathlib import Path
import numpy as np
from reciprocal_s10ab import load,write,digest,short_edges,permute,witnesses,reference,hit
from geometry_s10ac import Geometry,metric,overlap
from cycle_s10ac import gates
# order: top left to right, bottom left to right
LINKS=((0,1),(1,2),(3,4),(4,5),(0,3),(1,4),(2,5))
def fit(offsets):
    matrix=np.zeros((len(LINKS),5))
    for k,(i,j) in enumerate(LINKS):
        if i:matrix[k,i-1]=-1
        if j:matrix[k,j-1]=1
    pos=np.vstack([np.zeros((1,2)),np.linalg.lstsq(matrix,np.asarray(offsets),rcond=None)[0]])
    pos=np.rint(pos).astype(int)
    res=np.abs(np.asarray([pos[j]-pos[i] for i,j in LINKS])-offsets).max(axis=0)
    return pos.tolist(),res.tolist()
def max_collision(m,ids,pos):
    return max(overlap(m[ids[i]],m[ids[j]],pos[j][0]-pos[i][0],pos[j][1]-pos[i][1]) for i in range(len(ids)) for j in range(i+1,len(ids)))
def join(cycles,geo,long):
    by={}
    for q in cycles:
        a,b,c,d=q['ids'];by.setdefault((a,c),[]).append(q)
    result=[]
    for q in cycles:
        a,b,c,d=q['ids']
        for z in by.get((b,d),[]):
            _,e,_,f=z['ids'];ids=[a,b,e,c,d,f]
            if len({x//2 for x in ids})!=6:continue
            local=q['loose'] and z['loose'];recip=q['recip'] and z['recip']
            g=dict(ids=ids,score=q['score']+z['score'],local=local,recip=recip)
            if local:
                offsets=[]
                for i,j in LINKS[:4]:
                    u,v=ids[i],ids[j];lag=long[u][v][0];offsets.append((geo.long(u,v,lag),lag))
                offsets.extend(geo.short(ids[i],ids[j]) for i,j in LINKS[4:])
                if all(x is not None and y is not None for x,y in offsets):
                    pos,res=fit(offsets);col=max_collision(geo.m,ids,pos)
                    g.update(pos=pos,offsets=offsets,res=res,collision=col,global_=res[0]<=12 and res[1]<=32 and col<=.03,strict=res[0]<=12 and res[1]<=32 and col<=.01)
            result.append(g)
    return result
def enumerate_cycles(e,sh,h,d,geo):
    long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    for a,rows in e.items():
        for b,l,s,r in rows:
            for C,D,val,res,lo,both in witnesses(a,b,l,sh,long,h,d):
                g=geo.cycle(a,b,l,C,D,long[C][D][0]);ok=gates(g,both)
                yield dict(ids=[a,b,C,D],score=val,loose=bool(ok[3]),recip=bool(ok[4]))
def rank(groups):
    by={}
    for g in groups:
        if g.get('global_'):by.setdefault(str(g['ids'][0]),[]).append(g)
    out={}
    for k,rows in by.items():
        ordered=sorted(rows,key=lambda g:(-g['score'],g['ids']))
        first=[];seen=set()
        for g in ordered:
            j=g['ids'][1]//2
            if j not in seen:first.append(g);seen.add(j)
            if len(first)==3:break
        first+= [g for g in ordered if g not in first][:3-len(first)]
        out[k]=dict(count=len(ordered),top=first)
    return out
def render(imgs,g):
    ps=g['pos'];ids=g['ids'];ims=[imgs[i] for i in ids]
    x0=min(x for x,y in ps);y0=min(y for x,y in ps);x1=max(x+a.shape[1] for a,(x,y) in zip(ims,ps));y1=max(y+len(a) for a,(x,y) in zip(ims,ps))
    from geometry_s10ac import paper
    c=np.full((y1-y0,x1-x0,3),245,np.uint8)
    for a,(x,y) in zip(ims,ps):
        x-=x0;y-=y0;m=paper(a);c[y:y+len(a),x:x+a.shape[1]][m]=a[:,:,[2,1,0]][m]
    return c
def panel(imgs,options,path):
    from PIL import Image,ImageDraw,ImageFont
    panels=[render(imgs,g) for g in options];font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    w=max(p.shape[1] for p in panels)+28;h=max(p.shape[0] for p in panels)+60
    c=Image.new('RGB',(w*len(panels),h),'white');d=ImageDraw.Draw(c)
    for i,p in enumerate(panels):
        d.text((w*i+10,5),chr(65+i),fill='black',font=font);c.paste(Image.fromarray(p),(w*i+14,38))
    c.save(path)
def generate(repo,src,aa,ac,out):
    for folder,names in ((src,['frozen.sha256','family.sha256']),(aa,['frozen.sha256']),(ac,['frozen.sha256'])):
        for name in names:
            for line in (folder/name).read_text().splitlines():
                h,f=line.split();assert digest(folder/f)==h,f
    e={int(i):v for i,v in load(src/'edges.json').items()};long={i:{j:(l,r) for j,l,s,r in rows} for i,rows in e.items()}
    g=load(aa/'geometry.json');h,d=g['h'],g['d']
    with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    assert metric(imgs)==(h,d);geo=Geometry(imgs);sh=short_edges(repo/'docs/S09e/color.csv');rng=np.random.default_rng(2026121807)
    arms={'physical':sh,**{f'null{i:02d}':permute(sh,h,rng) for i in range(20)}}
    res={};tops={};groups={}
    for name,p in arms.items():
        cy=list(enumerate_cycles(e,p,h,d,geo))
        if name=='physical':
            old=[x for x in load(ac/'witnesses.json') if x['side']==0]
            assert [(x['ids'],x['loose'],x['recip']) for x in cy]==[(x['ids'],'loose'in x['pass_'],'recip_loose'in x['pass_']) for x in old]
        gs=join(cy,geo,long);groups[name]=gs;tops[name]=rank(gs)
        row=dict(graph=len(gs),local=sum(g['local'] for g in gs),recip=sum(g['recip'] for g in gs),global_=sum(bool(g.get('global_')) for g in gs),strict=sum(bool(g.get('strict')) for g in gs),global_recip=sum(bool(g.get('global_') and g['recip']) for g in gs),roots=len(tops[name]),multiple=sum(v['count']>=2 for v in tops[name].values()))
        res[name]=row;print(name,row,flush=True)
    write(out/'groups.json',groups);write(out/'top3.json',tops);write(out/'counts.json',res)
    folder=out/'panels';folder.mkdir(exist_ok=True);mapping={};prng=random.Random(2026121818)
    for i,(k,v) in enumerate((kv for kv in sorted(tops['physical'].items(),key=lambda z:int(z[0])) if kv[1]['count']>=2),1):
        opts=v['top'].copy();prng.shuffle(opts);name=f'{i:02}';panel(imgs,opts,folder/f'{name}.png');mapping[name]=dict(root=int(k),options={chr(65+j):g for j,g in enumerate(opts)})
    write(out/'blind_mapping.json',mapping)
    files=['groups.json','top3.json','counts.json','blind_mapping.json']+[str(p.relative_to(out)) for p in sorted(folder.glob('*.png'))]
    (out/'frozen.sha256').write_text(''.join(f'{digest(out/n)}  {n}\n' for n in files))
def assess(repo,out,src):
    for line in (out/'frozen.sha256').read_text().splitlines():
        h,f=line.split();assert digest(out/f)==h
    ref=reference(repo/'docs/S09h/directions.csv');e={int(i):v for i,v in load(src/'edges.json').items()}
    short=set()
    from short_s10z import key
    for r in csv.DictReader((repo/'docs/S09e/pairs.csv').open()):
        if r['axis']=='Y' and r['mode']=='combined':short.add(key(r))
    long={(i,j):l for i,rows in e.items() for j,l,s,r in rows}
    def hits(g):
        ids=g['ids'];a=[]
        for i,j in LINKS[:4]:
            u,v=ids[i],ids[j];a.append(bool(hit({'dst':v,'lag':long[u,v]},ref.get(u,[]))))
        b=[(ids[i],ids[j]^1) in short for i,j in LINKS[4:]]
        return a,b
    result={}
    for name,tops in load(out/'top3.json').items():
        d=dict(covered=0,first=0,top3=0,long_hits=0,short_hits=0,groups=len(tops),diverse=0)
        for k,r in tops.items():
            opts=r['top'];scores=[hits(g) for g in opts];a,b=scores[0]
            d['diverse']+=len({g['ids'][1]//2 for g in opts})>=2
            if int(k) in ref:
                d['covered']+=1;d['first']+=a[0];d['top3']+=any(x[0][0] for x in scores)
            d['long_hits']+=sum(a);d['short_hits']+=sum(b)
        result[name]=d
    write(out/'results.json',result);print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('repo',type=Path);p.add_argument('src',type=Path);p.add_argument('aa',type=Path);p.add_argument('ac',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    if a.action=='generate':generate(a.repo,a.src,a.aa,a.ac,a.out)
    else:assess(a.repo,a.out,a.src)
