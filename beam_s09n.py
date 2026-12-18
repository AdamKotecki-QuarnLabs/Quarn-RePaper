"""Blind iterative pilot. Never reads the reference."""
from beam_s09m import Search,ROOT,images,read,dump,load
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import sys
STAGES=(5,7,10)
ARMS=('HG','HT','RHG','RHT')
BONUS={0:0,1:-.5,2:.15,3:.5}
def engine(folder):return Search(images(folder),read(ROOT/'S09i/joint.csv'),.35)
def state(r):return tuple(tuple(t) for t in r['state'])
def normalize(rows):return [dict(state=state(r),score=r['score']) for r in rows]
def candidates(b,prev,k,n,repair):
    initial=b.expand([state(r) for r in prev])[:6]
    rows=list(initial);moves=[]
    if repair and n>=3:
        for r in initial[:3]:
            st=r['state']
            for drop,*_ in st:
                if drop==2*k:continue
                core=b.trim(st,2*k,drop)
                opts=[dict(state=core,score=0)]
                while len(opts[0]['state'])<n:
                    nxt=b.expand([opts[0]['state']])[:1]
                    if not nxt:break
                    opts=nxt
                if len(opts[0]['state'])!=n:continue
                rows.extend(opts);moves.append(dict(before=st,after=opts[0]['state'],drop=drop,core=core,score=opts[0]['score']))
    return b.choose(rows,6),moves
def init(folder,work):
    b=engine(folder)
    dark=[((a[:,:,2]<160)&(a[:,:,3]>0)).sum()/max(1,(a[:,:,3]>0).sum()) for a in b.img[::2]]
    exclude={39,107,109,154,162,170}
    seeds=sorted(np.random.default_rng(2026121809).choice([int(k) for k in np.argsort(dark)[-60:] if k not in exclude],4,replace=False).tolist())
    dump(work/'seeds.json',seeds);print('seeds frozen',len(seeds))
def panels(folder,work,n):
    b=engine(folder);seeds=load(work/'seeds.json')
    old=load(work/f'chosen{STAGES[STAGES.index(n)-1]}.json') if n!=5 else {f'{k}:{a}':b.start(k) for k in seeds for a in ARMS}
    start=STAGES[STAGES.index(n)-1]+1 if n!=5 else 2
    cases={};traces={}
    for key,prev in old.items():
        k,arm=key.split(':');k=int(k);b.reset();steps=[]
        for depth in range(start,n+1):
            opts,moves=candidates(b,prev,k,depth,arm.startswith('RH'))
            if not opts:opts=normalize(prev)
            steps.append(dict(depth=depth,options=opts,moves=moves))
            prev=opts[:3]
        cases[key]=opts;traces[key]=dict(steps=steps,calls=b.calls,unique=len(b.states))
    dump(work/f'candidates{n}.json',cases);dump(work/f'trace{n}.json',traces)
    rng=np.random.default_rng(2026121809+n)
    keys=[key for key in cases if key.endswith('T')];rng.shuffle(keys);mapping={}
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
    for idx,key in enumerate(keys):
        opts=cases[key];perm=rng.permutation(len(opts));label=f'R{n}_{idx+1:02d}'
        images_=[b.render(opts[int(i)]['state'],work/'_render.png') for i in perm]
        scale=min(1.,420/max(im.width for im in images_),630/max(im.height for im in images_))
        sheet=Image.new('RGB',(1410,1400),'white');d=ImageDraw.Draw(sheet)
        for panel,im in enumerate(images_):
            im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.LANCZOS)
            xx=panel%3*470;yy=panel//3*700
            d.text((xx+15,yy+13),chr(65+panel),font=font,fill='#142e44')
            sheet.paste(im,(xx+(470-im.width)//2,yy+53))
        sheet.save(work/'blind'/f'{label}.png')
        mapping[label]=[key,[int(i) for i in perm]]
    dump(work/f'mapping{n}.json',mapping)
def choose(folder,work,n):
    b=engine(folder);options=load(work/f'candidates{n}.json');mapping=load(work/f'mapping{n}.json');scores=load(work/f'judge{n}.json')
    assert set(scores)==set(mapping)
    chosen={k:rows[:3] for k,rows in options.items()};audit={}
    for label,(key,perm) in mapping.items():
        v=scores[label];assert len(v)==len(perm) and all(type(t)==int and t in BONUS for t in v)
        rows=[]
        for idx,r in zip(perm,v):
            row=dict(options[key][idx]);row.update(state=state(row),judge=r,combined=row['score']+BONUS[r]);rows.append(row)
        ranked=b.choose([dict(state=r['state'],score=r['combined']) for r in rows],3)
        orig={r['state']:r for r in rows}
        chosen[key]=[orig[r['state']] for r in ranked]
        audit[key]=rows
        if len(set(v))==1:assert [state(r) for r in chosen[key]]==[state(r) for r in options[key][:3]]
    dump(work/f'chosen{n}.json',chosen);dump(work/f'audit{n}.json',audit)
if __name__=='__main__':
    mode=sys.argv[1];folder,work=map(Path,sys.argv[2:4])
    if mode=='init':init(folder,work)
    elif mode=='panels':panels(folder,work,int(sys.argv[4]))
    elif mode=='choose':choose(folder,work,int(sys.argv[4]))
