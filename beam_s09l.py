"""Blind reconstruction beam. Only scan, masks and S09i candidates."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from context_s09e import images
from rank_s09k import Geometry
from edges_s09a import read
ROOT=Path(__file__).parent/'docs'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def load(p):return json.loads(p.read_text())
class Beam:
    def __init__(self,img,rows):
        self.img=img;self.g=Geometry(img);self.edges=defaultdict(dict)
        for r in rows:
            rank=int(r['rank'])
            if not rank:continue
            axis='X' if r['side'] in 'RL' else 'Y'
            i=2*(int(r['src'])-1)+int(r['side'] in 'LT')
            j=2*(int(r['dst'])-1)+(i%2^int(r['turn']))
            if axis=='X':
                dy=int(r['lag']);dx=self.g.long(i,j,dy)
            else:dx=0;dy=self.g.short(i,j)
            if dx==999:continue
            for a,b,x,y in [(i,j,dx,dy),(j,i,-dx,-dy),(i^1,j^1,-dx,-dy+len(img[i])-len(img[j])),(j^1,i^1,dx,dy+len(img[j])-len(img[i]))]:
                key=(b,x,y,axis)
                self.edges[a][key]=max(self.edges[a].get(key,0),1/rank)
    @lru_cache(maxsize=200000)
    def overlap(self,i,j,x,y):
        a,b=self.g.m[i],self.g.m[j];y0=max(0,y);y1=min(len(a),len(b)+y);x0=max(0,x);x1=min(97,97+x)
        if x1<=x0 or y1<=y0:return 0.
        return float(np.logical_and(a[y0:y1,x0:x1],b[y0-y:y1-y,x0-x:x1-x]).sum()/min(self.g.area[i],self.g.area[j]))
    def contacts(self,state):
        out=[]
        for a,x,y in state:
            for b,u,v in state:
                if a>=b:continue
                match=[(w,axis,dx,dy) for (j,dx,dy,axis),w in self.edges[a].items() if j==b and abs(u-x-dx)<=8 and abs(v-y-dy)<=29]
                if match:
                    w,axis,dx,dy=max(match)
                    out.append((a,b,axis,w,dx,dy))
        return out
    def score(self,state):
        return sum(r[3] for r in self.contacts(state))/max(1,len(state)-1)
    def expand(self,states):
        results={}
        for state in states:
            st=tuple(tuple(r) for r in state)
            ids={r[0]//2 for r in st}
            for a,x,y in st:
                for (b,dx,dy,axis),w in self.edges[a].items():
                    if b//2 in ids:continue
                    u,v=x+dx,y+dy
                    if any(self.overlap(i,b,u-xx,v-yy)>.01 for i,xx,yy in st):continue
                    nxt=tuple(sorted((*st,(b,u,v))))
                    if nxt not in results:results[nxt]=self.score(nxt)
        order=sorted(results,key=lambda s:(-results[s],s))
        # Prefer diversity in the actual adjacency graph, then exact spatial alternatives.
        out=[];extra=[];seen=set()
        for state in order:
            sig=tuple((a,b,axis) for a,b,axis,*_ in self.contacts(state))
            (extra if sig in seen else out).append(dict(state=state,score=results[state]));seen.add(sig)
        return out+extra
    def start(self,k):return [dict(state=((k*2,0,0),),score=0)]
    def greedy(self,k,width,depth=5):
        history=[self.start(k)]
        for _ in range(2,depth+1):
            nxt=self.expand([r['state'] for r in history[-1]])[:width]
            if not nxt:break
            history.append(nxt)
        return history
    def render(self,state,path):
        st=tuple(tuple(r) for r in state)
        minx=min(x for _,x,y in st);miny=min(y for _,x,y in st)
        maxx=max(x+97 for _,x,y in st);maxy=max(y+len(self.img[i]) for i,x,y in st)
        im=Image.new('RGB',(maxx-minx,maxy-miny),'#142e44')
        for i,x,y in st:
            p=Image.fromarray(self.img[i][:,:,[2,1,0,3]])
            im.paste(p,(x-minx,y-miny),p)
        im.save(path)
        return im
def engine(folder):return Beam(images(folder),read(ROOT/'S09i/joint.csv'))
def geometry(folder,work):
    b=engine(folder);results=[]
    for k in range(len(b.img)//2):
        for width in (1,3):
            h=b.greedy(k,width)
            results.append(dict(seed=k,beam=width,history=h))
    dump(work/'geometry.json',results)
    dark=[((a[:,:,2]<160)&(a[:,:,3]>0)).sum()/max(1,(a[:,:,3]>0).sum()) for a in b.img[::2]]
    seeds=sorted(np.random.default_rng(20261218).choice(np.argsort(dark)[-60:],6,replace=False).tolist())
    dump(work/'seeds.json',seeds)
    print(seeds)
def panels(folder,work,step):
    b=engine(folder);seeds=load(work/'seeds.json')
    old=load(work/f'chosen{step-1}.json') if step>2 else {f'{k}:{width}':b.start(k) for k in seeds for width in (1,3)}
    cases={}
    for key,states in old.items():
        opts=b.expand([r['state'] for r in states])[:6]
        if not opts: opts=states
        cases[key]=opts
    dump(work/f'candidates{step}.json',cases)
    # Each case rendered independently, labels conceal numbers and geometry scores.
    font=ImageFont.truetype(FONT,24)
    rng=np.random.default_rng(20261218+step)
    order=list(cases);rng.shuffle(order);mapping={}
    for idx,key in enumerate(order):
        opts=cases[key];perm=rng.permutation(len(opts)); label=f'C{idx+1:02d}'
        sheet=Image.new('RGB',(1200,1100),'white');d=ImageDraw.Draw(sheet)
        d.text((24,14),f'Case {label}  /  judge visible continuity only',font=font,fill='#142e44')
        for panel,ix in enumerate(perm):
            im=b.render(opts[int(ix)]['state'],work/f'_render.png')
            im.thumbnail((370,473));xx=panel%3*400;yy=panel//3*515+57
            d.text((xx+15,yy),chr(65+panel),font=font,fill='#142e44')
            sheet.paste(im,(xx+(400-im.width)//2,yy+40))
        sheet.save(work/f'round{step}_{label}.png')
        mapping[label]=[key,[int(i) for i in perm]]
    dump(work/f'mapping{step}.json',mapping)
def choose(work,step):
    options=load(work/f'candidates{step}.json');map_=load(work/f'mapping{step}.json')
    scores=load(work/f'judge{step}.json');win={};audit={}
    assert set(scores)==set(map_)
    for label,(key,perm) in map_.items():
        v=scores[label];assert len(v)==len(perm) and all(type(t)==int and 0<=t<=3 for t in v)
        opts=options[key];width=int(key.split(':')[1]); rows=[]
        for idx,r in zip(perm,v):
            row=dict(opts[idx]);row.update(judge=r,combined=row['score']+{0:0,1:-.5,2:.15,3:.5}[r]);rows.append(row)
        rows.sort(key=lambda r:(-r['combined'],-r['score'],r['state']))
        win[key]=rows[:width];audit[key]=rows
    dump(work/f'chosen{step}.json',win);dump(work/f'audit{step}.json',audit)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='geometry':geometry(*map(Path,sys.argv[2:]))
    if mode=='panels':panels(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]))
    if mode=='choose':choose(Path(sys.argv[2]),int(sys.argv[3]))
