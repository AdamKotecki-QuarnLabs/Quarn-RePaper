"""One- and two-piece stability checks on a completed anonymous layout."""
import numpy as np
from assemble_s07 import edge_matrices,seam_cost


def white_frame(x):
    a = 255-x.astype(np.int64)
    reverse = np.arange(len(a))^1
    return np.stack([(v+v[reverse]).sum(1) for v in (a[:,0,:],a[:,-1,:])] +
                    [(a[:,:,i]+a[reverse,:,j]).sum(1) for i,j in [(0,-1),(-1,0)]])


def energy(grid,costs,frame):
    return seam_cost(grid,costs)+sum(int(frame[k,edge].sum()) for k,edge in enumerate(
        (grid[0],grid[-1],grid[:,0],grid[:,-1])))


def min_change(grid,costs,frame):
    """Minimum exact energy change among face flips and swaps (including flips)."""
    height,width = grid.shape
    n = grid.size
    flat = grid.ravel()
    if sorted(flat//2)!=list(range(n)) or len(frame[0])!=2*n:
        raise ValueError("Incomplete grid")
    # Temporarily zero same-piece costs. They arise only at the shared
    # edge of adjacent positions during a simultaneous swap.
    right,down = [np.where(np.isfinite(m),m,0).astype(np.int64) for m in costs]
    local = np.zeros((height,width,2*n),dtype=np.int64)
    local[:-1] += down.T[grid[1:]]
    local[1:] += down[grid[:-1]]
    local[:,:-1] += right.T[grid[:,1:]]
    local[:,1:] += right[grid[:,:-1]]
    local[0] += frame[0]
    local[-1] += frame[1]
    local[:,0] += frame[2]
    local[:,-1] += frame[3]
    local = local.reshape(n,-1)
    pos = np.arange(n)
    delta = local-local[pos,flat,None]
    best = int(delta[pos,flat^1].min())
    p,q = np.triu_indices(n,1)
    across = (q==p+1)&(p//width==q//width)
    below = q==p+width
    for fa in (0,1):
        for fb in (0,1):
            a,b = flat[q]^fa,flat[p]^fb
            changes = delta[p,a]+delta[q,b]
            for mask,mat in ((across,right),(below,down)):
                # The old shared seam was subtracted twice. Add back one
                # instance, plus the new shared seam not present in local.
                changes[mask] += mat[flat[p[mask]],flat[q[mask]]]+mat[a[mask],b[mask]]
            if len(changes):
                best = min(best,int(changes.min()))
    return best
