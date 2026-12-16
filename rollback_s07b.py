"""Resolve competing signed grid constraints on paired anonymous images."""
from collections import Counter
import numpy as np
from assemble_s07 import (mutual, normalize, mirror, layouts, seam_cost,
                          border_widths, frame)
from run_s07 import SHAPE


def canonical(axis,i,j):
    # The reverse photograph is mirrored horizontally, not vertically.
    other = (j^1,i^1) if axis==0 else (i^1,j^1)
    return (axis,*min((i,j),other))


def proposals(costs):
    strength = {}
    for axis,m in enumerate(costs):
        second_out = np.partition(m,1,axis=1)[:,1]
        second_in = np.partition(m,1,axis=0)[1]
        for i,j in mutual(m):
            competitor = min(second_out[i],second_in[j])
            confidence = 1-m[i,j]/competitor
            diff = competitor-m[i,j]
            edge = canonical(axis,int(i),int(j))
            strength[edge] = (float(confidence),float(diff))
    return sorted(strength,key=lambda e:(-strength[e][0],-strength[e][1],e))


class Placement:
    def __init__(self,n,shape=SHAPE):
        self.by_id = [{i:(0,0,2*i)} for i in range(n)]
        self.shape = shape

    def add(self,edge):
        """Return a rejection reason or None. A failed trial changes no positions."""
        axis,i,j = edge
        a,b = self.by_id[i//2],self.by_id[j//2]
        y,x,face = a[i//2]
        ry,rx,target = b[j//2]
        flip = face!=i
        yy = y+axis
        xx = x+(0 if axis else (-1 if flip else 1))
        expected = j^int(flip)
        if a is b:
            if target!=expected:
                return "face"
            if (ry,rx)!=(yy,xx):
                return "offset"
            return None
        invert = int(target!=expected)
        sign = 1-2*invert
        moved = {k:(yy+r-ry,xx+sign*(c-rx),t^invert) for k,(r,c,t) in b.items()}
        candidate = {**a,**moved}
        occupied = {(r,c) for r,c,_ in candidate.values()}
        if len(occupied)!=len(candidate):
            return "collision"
        rows,cols = zip(*occupied)
        if max(rows)-min(rows)>=self.shape[0] or max(cols)-min(cols)>=self.shape[1]:
            return "extent"
        for k in candidate:
            self.by_id[k] = candidate
        return None

    def parts(self):
        items = []
        for i,a in enumerate(self.by_id):
            if min(a)==i:
                p = normalize(list(a.values()))
                if a[i][2]%2:
                    p = mirror(p)
                items.append(p)
        return sorted(items,key=len,reverse=True)


def rollback(edges,n,shape=SHAPE):
    state = Placement(n,shape)
    keep,removed = [],{}
    for e in edges:
        reason = state.add(e)
        if reason:
            removed[e] = reason
        else:
            keep.append(e)
    return keep,removed,state.parts()


def pack(images,costs,parts,shape=SHAPE,limit=200000):
    if len(parts)>12:
        return None,"too_many"
    widths = border_widths(images)
    best = None
    winner = None
    try:
        for g in layouts(parts,shape,limit):
            key = (-frame(g,widths)-frame(g[:,::-1]^1,widths),seam_cost(g,costs))
            if best is None or key<best:
                winner,best = g,key
            elif key==best:
                winner = None
    except ValueError as exc:
        if str(exc)=="Placement limit":
            return None,"limit"
        raise
    if best is None:
        return None,"no_fit"
    if winner is None:
        return None,"tied"
    return winner,"unique"
