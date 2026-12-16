"""Post-hoc sensitivity check after examining the two remaining layout errors."""
from functools import lru_cache
import numpy as np
from assemble_s07 import edge_matrices
from veto_s07b import white_frame


@lru_cache(maxsize=4)
def moves(n,horizontal):
    # The outer border and perpendicular neighbours are fixed. Include
    # every interval, every non-trivial rotation and a physical flip.
    identity = np.arange(n)
    permutations = [identity]
    flips = [np.zeros(n,dtype=int)]
    for length in range(2,n+1):
        for start in range(n-length+1):
            s = slice(start,start+length)
            for k in range(1,length):
                p = identity.copy()
                p[s] = np.roll(p[s],k)
                permutations.append(p)
                flips.append(np.zeros(n,dtype=int))
            p = identity.copy()
            if horizontal:
                p[s] = p[s][::-1]
            f = np.zeros(n,dtype=int)
            f[s] = 1
            permutations.append(p)
            flips.append(f)
    return np.stack(permutations),np.stack(flips)


def line_change(grid,along,cross,outer,perpendicular,horizontal):
    lines,n = grid.shape
    p,f = moves(n,horizontal)
    pos = np.arange(n)
    low = np.inf
    for i,line in enumerate(grid):
        below = cross.T[grid[i+1]] if i+1<lines else perpendicular[1]
        above = cross[grid[i-1]] if i>0 else perpendicular[0]
        per = above+below
        candidates = line[p]^f
        costs = per[pos,candidates].sum(1)
        costs += along[candidates[:,:-1],candidates[:,1:]].sum(1)
        costs += outer[0,candidates[:,0]]+outer[1,candidates[:,-1]]
        low = min(low,costs[1:].min()-costs[0])
    return int(low)


def block_change(grid,images):
    right,down = edge_matrices(images)
    frame = white_frame(images)
    return min(line_change(grid,right,down,frame[2:],frame[:2],True),
               line_change(grid.T,down,right,frame[:2],frame[2:],False))
