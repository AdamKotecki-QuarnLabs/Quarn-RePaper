"""Experimental, image-only consistency checks on existing S08c groups."""
from dataclasses import dataclass
import numpy as np
from assemble_s07 import normalize
from faces_s08d import components, reverse
from measure_s08 import visible
from group_s08c import contacts


@dataclass(frozen=True)
class Strip:
    blank: bool
    shade: bool
    lines: tuple


def strips(planes):
    """Scan from the seam inward. Each plane is depth by span."""
    depth=planes.shape[1]
    if depth<12:
        raise ValueError("At least 12 pixels per dimension")
    quiet=(planes[:,4:4+depth//2]<160).mean((1,2))<.001
    shaded=(planes[:,0]<239).mean(1)>=.70
    dark=(planes<128).mean(2)>=.75
    result=[]
    for blank,shade,mask in zip(quiet,shaded,dark):
        points=()
        if not mask[0] and mask.any():
            starts,ends=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2).T
            points=tuple(((starts+ends-1)/2).tolist())
        result.append(Strip(bool(blank),bool(shade),points))
    return result


def describe(images):
    if images.ndim!=3 or images.dtype!=np.uint8 or len(images)%2:
        raise ValueError("Expected paired uint8 images")
    result=[]
    for i in range(0,len(images),128):
        x=images[i:i+128]
        y=x.transpose(0,2,1)
        result.extend(zip(strips(y),strips(y[:,::-1]),strips(x),strips(x[:,::-1])))
    return result


def border(left,right):
    return left.blank and right.blank and (left.shade or right.shade)


def mismatch(a,b):
    if min(len(a),len(b))<2 or len(a)+len(b)<5:
        return False
    gaps=[y-x for line in (a,b) for x,y in zip(line,line[1:])]
    pitch=float(np.median(gaps))
    tol=max(2.,pitch*.1)
    return (max(abs(g-pitch) for g in gaps)<=tol and abs(a[0]+1+b[0]-pitch)>tol)


def flags(features,e):
    axis,i,j=e
    _,u,v=reverse(e)
    end,start=2*axis+1,2*axis
    a,b=features[i][end],features[j][start]
    c,d=features[u][end],features[v][start]
    rim=(border(a,c) or border(b,d)) if axis else (border(a,d) or border(b,c))
    table=mismatch(a.lines,b.lines) or mismatch(c.lines,d.lines)
    return rim,table


def split(parts,blocked):
    """Count what is actually visible after splitting, including indirect paths."""
    out=[]
    for part in parts:
        edges=visible(part)
        if not edges.intersection(blocked):
            out.append(part)
            continue
        nodes={t//2:(r,c,t) for r,c,t in part}
        links=[(i//2,j//2) for axis,i,j in edges-blocked]
        for piece in components(nodes,links):
            out.append(normalize([nodes[t] for t in piece]))
    return sorted(out,key=len,reverse=True)


def controls(features,parts):
    flags_by_edge={e:flags(features,e) for e in contacts(parts)}
    masks={key:{e for e,v in flags_by_edge.items() if v[k]}
           for k,key in enumerate(('border','table'))}
    masks["both"]=masks["border"]|masks["table"]
    return masks


def reconstruct(images):
    from decide_s08c import reconstruct as previous
    parts,_,_=previous(images)
    masks=controls(describe(images),parts)
    return split(parts,masks["both"]),parts,masks
