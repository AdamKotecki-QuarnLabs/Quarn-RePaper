"""Anonymous two-sided image context. No access to coordinates, page IDs or key."""
import numpy as np
from assemble_s07 import edge_matrices
from duplex_s08 import layouts,supported
from rollback_s07b import proposals,rollback

WIDTHS = (1,4,12,24)


def bands(x,axis,width):
    # One value per coordinate along the seam. Sum before converting to float.
    if axis==0:
        a,b = x[:,:,-width:].sum(2),x[:,:,:width].sum(2)
    else:
        a,b = x[:,-width:,:].sum(1),x[:,:width,:].sum(1)
    return 255.-a/width,255.-b/width


def scores(x,axis,widths):
    """Cumulative Dice distance of bands on both faces. Blank/blank gives no vote."""
    n = len(x)
    flip = np.arange(n)^1
    same = (flip//2)[:,None]==(flip//2)
    top = np.zeros((n,n))
    bot = np.zeros_like(top)
    for w in widths:
        a,b = bands(x,axis,w)
        cross = 2*(a@b.T)
        energy = (a*a).sum(1)[:,None]+(b*b).sum(1)[None,:]
        for acc,v in [(top,cross),(bot,energy)]:
            other = v[np.ix_(flip,flip)]
            acc += v+(other.T if axis==0 else other)
        s = 1.-np.divide(top,bot,out=np.zeros_like(top),where=bot>0)
        s = np.maximum(0,s).round(10)
        s[same] = np.inf
        yield s


def extensions(x,widths=WIDTHS):
    if (x.ndim!=3 or x.dtype!=np.uint8 or len(x)%2 or len(x)<4 or
            min(x.shape[1:])<max(widths)):
        raise ValueError("Expected pairs of grayscale uint8 tiles at least as wide as the bands")
    return {w:proposals(m) for w,m in zip(widths,zip(scores(x,0,widths),scores(x,1,widths)))}


def grow(n,base,extra):
    frozen = set(base)
    links,rejected,_ = rollback(list(base)+[e for e in extra if e not in frozen],n)
    confirmed = supported(links)
    if not frozen.issubset(confirmed):
        raise ValueError("Lost original cycle")
    _,failed,parts = rollback(confirmed,n)
    if failed:
        raise ValueError("Invalid component")
    return parts,confirmed


def variants(x):
    _,baseline,base = layouts(edge_matrices(x))
    yield "s08",baseline,base
    opts = extensions(x)
    for w in WIDTHS:
        yield f"w{w}",*grow(len(x)//2,base,opts[w])
    for a,b in [(4,12),(12,24)]:
        also = set(opts[b])
        yield f"w{a}x{b}",*grow(len(x)//2,base,[e for e in opts[a] if e in also])
    _,single = grow(len(x)//2,base,opts[1])
    also = set(opts[12])
    yield "extra",*grow(len(x)//2,single,[e for e in opts[4] if e in also])
