"""Exact S08c contact queries for repeated removal of two or three anonymous tiles."""
import numpy as np
from rollback_s07b import Placement,canonical
from assemble_s07 import normalize,mirror,edge_matrices
from context_s08b import scores
from group_s08c import contacts,features
from duplex_s08 import supported
from decide_s08c import choose


class Best:
    """Keep two extra candidates beyond all potentially removed faces."""
    def __init__(self,m,limit=2):
        k=2*limit+2
        idx=np.argpartition(m,k-1,axis=1)[:,:k]
        order=np.argsort(np.take_along_axis(m,idx,axis=1),axis=1)
        self.idx=np.take_along_axis(idx,order,axis=1)
        self.val=np.take_along_axis(m,self.idx,axis=1)

    def remaining(self,absent):
        active=~absent[self.idx]
        first=active.argmax(axis=1)
        rows=np.arange(len(first))
        active[rows,first]=False
        second=active.argmax(axis=1)
        return self.idx[rows,first],self.val[rows,first],self.val[rows,second]


class Ranking:
    def __init__(self,matrices,limit=2):
        self.axes=[(Best(m,limit),Best(m.T,limit)) for m in matrices]

    def proposals(self,absent):
        strength={}
        for axis,(left,right) in enumerate(self.axes):
            dst,cost,second=left.remaining(absent)
            src,_,other=right.remaining(absent)
            alternative=np.minimum(second,other[dst])
            ok=(~absent)&(src[dst]==np.arange(len(dst)))&(cost<alternative)
            for i in np.flatnonzero(ok):
                key=canonical(axis,int(i),int(dst[i]))
                strength[key]=(float(1-cost[i]/alternative[i]),float(alternative[i]-cost[i]))
        return sorted(strength,key=lambda e:(-strength[e][0],-strength[e][1],e))


def components(edges,n):
    """Same placement constraints. Skip normalization of disconnected singletons."""
    state=Placement(n)
    kept=[]
    for e in edges:
        if not state.add(e):
            kept.append(e)
    groups=[]
    for i,cells in enumerate(state.by_id):
        if len(cells)==1 or i!=min(cells):
            continue
        p=normalize(list(cells.values()))
        groups.append(mirror(p) if cells[i][2]%2 else p)
    return kept,sorted(groups,key=len,reverse=True)


class Pool:
    def __init__(self,images,limit=2):
        if limit not in (2,3):
            raise ValueError("Invalid removal limit")
        self.limit=limit
        if images.ndim!=3 or images.dtype!=np.uint8 or len(images)%2 or len(images)<12:
            raise ValueError("Expected at least six pairs of uint8 images")
        self.x=images
        self.raw=Ranking(edge_matrices(images),limit)
        self.dice=[next(scores(images,a,(1,))) for a in range(2)]
        self.extra=Ranking(self.dice,limit)

    def solve(self,tiles):
        if len(tiles)>self.limit or any(t<0 or t>=len(self.x)//2 for t in tiles):
            raise ValueError("Bad exclusions")
        absent=np.zeros(len(self.x)//2,dtype=bool)
        absent[list(tiles)]=True
        mask=np.repeat(absent,2)
        n=len(absent)
        kept,raw=components(self.raw.proposals(mask),n)
        base=supported(kept)
        _,old=components(base,n)
        frozen=set(base)
        extra=self.extra.proposals(mask)
        grown,_=components(base+[e for e in extra if e not in frozen],n)
        links=supported(grown)
        if not frozen<=set(links):
            raise ValueError("Lost baseline")
        _,full=components(links,n)
        # S08c uses the original group sizes even for singletons attached later.
        members={t//2 for p in old for r,c,t in p}
        needed={t//2 for p in full if len(p)>=4 for r,c,t in p}
        old.extend(((0,0,2*t),) for t in sorted(needed-members))
        # Mask removed faces even for the secondary (diagnostic) margin statistic.
        saved=[(m[mask,:].copy(),m[:,mask].copy()) for m in self.dice]
        try:
            for m in self.dice:
                m[mask,:]=np.inf
                m[:,mask]=np.inf
            stats=features(self.x,old,full,links,contacts(raw),self.dice)
            out,_=choose(old,full,stats)
        finally:
            for m,(rows,cols) in zip(self.dice,saved):
                m[mask,:]=rows
                m[:,mask]=cols
        edges=contacts(out)
        if any(mask[i] or mask[j] for _,i,j in edges):
            raise ValueError("Excluded image selected")
        return edges
