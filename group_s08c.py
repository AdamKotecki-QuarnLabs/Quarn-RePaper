"""Assess a proposed extension as one unit. No access to page IDs or positions."""
import numpy as np
from measure_s08 import visible
from context_s08b import grow,proposals
from duplex_s08 import layouts


def contacts(parts):
    return set().union(*(visible(p) for p in parts))


def prepare(costs,dice):
    raw,parts,base = layouts(costs)
    extra = proposals(dice)
    all_parts,links = grow(len(costs[0])//2,base,extra)
    return parts,base,all_parts,links,contacts(raw),extra


def seam(images,e):
    axis,i,j = e
    sides = [(i,j),(i^1,j^1) if axis else (j^1,i^1)]
    a,b = [],[]
    for left,right in sides:
        x,y = images[left],images[right]
        if axis:
            x,y = x.T,y.T
        a.append(x[:,-4:][:,::-1])
        b.append(y[:,:4])
    a,b = np.vstack(a).astype(float),np.vstack(b).astype(float)
    jumps = np.abs(a[:,0]-b[:,0]).sum()/255
    inner = (np.abs(np.diff(a,axis=1)).sum()+np.abs(np.diff(b,axis=1)).sum())/(6*255)
    return (jumps+1)/(inner+1), (jumps-inner)/np.sqrt(1+inner)


def features(images,parts,all_parts,links,raw,dice):
    by_id = {t//2:k for k,p in enumerate(parts) for r,c,t in p}
    old = contacts(parts)
    explicit = set(links)
    for k,p in enumerate(all_parts):
        if len(p)<4:
            continue
        new = sorted(visible(p)-old)
        if not new:
            continue
        group_ids = sorted({by_id[t//2] for r,c,t in p})
        anchor = max(len(parts[j]) for j in group_ids)
        distances = [float(dice[a][i,j]) for a,i,j in new if (a,i,j) in explicit]
        margins = []
        for a,i,j in new:
            if (a,i,j) not in explicit:
                continue
            m = dice[a]
            other = min(np.partition(m[i],1)[1],np.partition(m[:,j],1)[1])
            margins.append(float(other-m[i,j]))
        jumps,z = zip(*(seam(images,e) for e in new))
        def avg(values):
            return round(float(np.mean(values)),6)
        attrs = dict(size=len(p),anchor=anchor,added=len(new),direct=len(distances),
                     support=sum(e in raw for e in new),worst=round(max(distances),6),
                     mean=avg(distances),margin=round(min(margins),6),avg_margin=avg(margins),
                     jump=round(float(max(jumps)),6),z=round(float(max(z)),6),avg_z=avg(z))
        yield k,group_ids,new,attrs
