"""Exploratory repair, no reference key."""
from beam_s09l import Beam, dump, load
from context_s09e import images
from edges_s09a import read
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import sys,time,hashlib
ROOT=Path(__file__).parent/'docs'
ARMS={'B':(3,0,False,5),'W':(6,0,False,5),'H':(3,.35,False,5),'R':(3,0,True,5),'RH':(3,.35,True,5),'P':(3,0,False,10),'PRH':(3,.35,True,10)}
def pool(rows,n):
    if n==5:return rows
    groups=defaultdict(list)
    for r in rows:groups[r['src']].append(r)
    out=[]
    for src,rs in groups.items():
        chosen=[dict(r) for r in rs if int(r['rank'])]
        seen={r['dst'] for r in chosen}; rank=max([int(r['rank']) for r in chosen]+[5])
        for r in sorted(rs,key=lambda r:(int(r['side_rank']),-float(r['score']),r['side'],int(r['dst']),int(r['turn']))):
            if rank>=n:break
            if r['dst'] in seen:continue
            rank+=1;seen.add(r['dst']);chosen.append(dict(r,rank=str(rank)))
        out.extend(chosen)
    return out
class Search(Beam):
    def __init__(self,img,rows,h):
        super().__init__(img,rows);self.h=h
        self.reset()
    def reset(self):
        self.calls=0;self.states=set();self.moves=[]
    @lru_cache(maxsize=60000)
    def contacts(self,state):
        return super().contacts(state)
    def score(self,state):
        self.calls+=1;self.states.add(state)
        c=self.contacts(state)
        return (sum(r[3] for r in c)+self.h*sum(r[2]=='X' for r in c))/max(1,len(state)-1)
    def choose(self,rows,width):
        unique={r['state']:r for r in rows};out=[];extra=[];seen=set()
        for state,r in sorted(unique.items(),key=lambda x:(-x[1]['score'],x[0])):
            sig=tuple((a,b,axis) for a,b,axis,*_ in self.contacts(state))
            (extra if sig in seen else out).append(r);seen.add(sig)
        return (out+extra)[:width]
    def trim(self,st,root,drop):
        rest=tuple(r for r in st if r[0]!=drop)
        seen={root}
        while True:
            new=set(seen)
            for a,b,*_ in self.contacts(rest):
                if a in seen or b in seen:new.update((a,b))
            if new==seen:break
            seen=new
        return tuple(r for r in rest if r[0] in seen)
    def search(self,k,width,repair):
        self.reset();history=[self.start(k)]
        for n in range(2,6):
            initial=self.expand([r['state'] for r in history[-1]])[:width]
            if not initial:break
            rows=list(initial);moves=[]
            if repair and n>=3:
                for r in initial:
                    st=r['state']
                    for drop,*_ in st:
                        if drop==2*k:continue
                        core=self.trim(st,2*k,drop)
                        opts=[dict(state=core,score=0)]
                        while len(opts[0]['state'])<n:
                            nxt=self.expand([opts[0]['state']])[:1]
                            if not nxt:break
                            opts=nxt
                        if len(opts[0]['state'])!=n:continue
                        candidate=opts[0];rows.append(candidate)
                        moves.append(dict(before=st,after=candidate['state'],drop=drop,core=core,score=candidate['score']))
            selected=self.choose(rows,width) if repair else initial
            init={r['state'] for r in initial};selected_states={r['state'] for r in selected}
            for m in moves:
                m.update(stage=n,selected=m['after'] in selected_states and m['after'] not in init)
            self.moves.extend(moves);history.append(selected)
        return history
def run(folder,work,arm):
    width,h,repair,size=ARMS[arm]
    b=Search(images(folder),pool(read(ROOT/'S09i/joint.csv'),size),h)
    results=[];t=time.perf_counter()
    for k in range(len(b.img)//2):
        t0=time.perf_counter();history=b.search(k,width,repair)
        results.append(dict(seed=k,history=history,calls=b.calls,unique=len(b.states),seconds=time.perf_counter()-t0,moves=b.moves))
    dump(work/f'{arm}.json',results)
    print(arm,round(time.perf_counter()-t,2),sum(r['calls'] for r in results),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
