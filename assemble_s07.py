"""Exploratory exact packing of mutual-nearest components, anonymous pairs only."""
import numpy as np
from run_s07 import paired_cost,SHAPE


def mutual(m):
    # Strictly better than every competitor for both endpoints.
    second_row = np.partition(m,1,axis=1)[:,1,None]
    second_col = np.partition(m,1,axis=0)[None,1,:]
    return np.argwhere(m<np.minimum(second_row,second_col))


def normalize(items):
    yy,xx,tt = np.array(items).T
    return tuple(sorted(zip((yy-yy.min()).tolist(),(xx-xx.min()).tolist(),tt.tolist())))


def mirror(component):
    return normalize([(r,-c,t^1) for r,c,t in component])


def components(costs):
    adj = [[] for _ in range(len(costs[0]))]
    for mat,(dy,dx) in zip(costs,[(0,1),(1,0)]):
        for i,j in mutual(mat):
            adj[i].append((j,dy,dx))
            adj[j].append((i,-dy,-dx))
    seen = set()
    parts = []
    for t in range(0,len(adj),2):
        if t//2 in seen:
            continue
        coords = {}
        stack = [(t,0,0)]
        while stack:
            i,y,x = stack.pop()
            if i in coords:
                if coords[i]!=(y,x):
                    raise ValueError("Inconsistent cycle")
                continue
            if i//2 in seen or (y,x) in coords.values():
                raise ValueError("Face or position conflict")
            seen.add(i//2)
            coords[i] = (y,x)
            stack.extend((j,y+dy,x+dx) for j,dy,dx in adj[i])
        parts.append(normalize([(y,x,i) for i,(y,x) in coords.items()]))
    return sorted(parts,key=len,reverse=True)


def options(part,shape,reflect):
    h,w = shape
    for p in ([part,mirror(part)] if reflect else [part]):
        for y in range(h-max(r for r,c,i in p)):
            for x in range(w-max(c for r,c,i in p)):
                places = [(r+y)*w+c+x for r,c,i in p]
                yield sum(1<<index for index in places),places,[i for r,c,i in p]


def layouts(parts,shape,limit=None):
    # Fix the largest component to remove the global mirror symmetry.
    if sum(map(len,parts))!=np.prod(shape):
        raise ValueError("Wrong number of pieces")
    a = np.empty(int(np.prod(shape)),int)
    moves = [list(options(p,shape,k!=0)) for k,p in enumerate(parts)]
    visits = 0
    def visit(i,used):
        nonlocal visits
        visits += 1
        if limit is not None and visits>limit:
            raise ValueError("Placement limit")
        if i==len(moves):
            yield a.reshape(shape).copy()
            return
        for mask,idx,values in moves[i]:
            if mask&used:
                continue
            a[idx] = values
            yield from visit(i+1,used|mask)
    yield from visit(0,0)


def render(images,grid):
    h,w = images.shape[1:]
    return images[grid].transpose(0,2,1,3).reshape(grid.shape[0]*h,grid.shape[1]*w)


def seam_cost(grid,costs):
    a,b = costs
    return int(a[grid[:,:-1],grid[:,1:]].sum()+b[grid[:-1],grid[1:]].sum())


def border_widths(images):
    # Number of completely blank lines before the first dark pixel.
    def blank(a):
        return np.argmax(np.pad(a.min(2)<128,((0,0),(0,1)),constant_values=True),axis=1)
    x = images.transpose(0,2,1)
    return np.stack([blank(images),blank(images[:,::-1]),blank(x),blank(x[:,::-1])])


def frame(grid,widths):
    return sum(int(widths[k,index].min()) for k,index in enumerate(
        [grid[0],grid[-1],grid[:,0],grid[:,-1]]))


def edge_matrices(images):
    return [sum(paired_cost(images,axis)) for axis in ("right","down")]


def assemble(images,shape=SHAPE,limit=None):
    """No answer key, filename, side selection or fixed component sizes."""
    costs = edge_matrices(images)
    parts = components(costs)
    widths = border_widths(images)
    count = 0
    best,raw = (np.inf,np.inf),np.inf
    winners,edge_only = [],[]
    margin_ties = 0
    for g in layouts(parts,shape,limit):
        count += 1
        seam = seam_cost(g,costs)
        if seam<raw:
            raw,edge_only = seam,[]
        if seam==raw:
            edge_only.append(g)
        penalty = -frame(g,widths)-frame(g[:,::-1]^1,widths)
        if penalty<best[0]:
            margin_ties = 0
        if penalty<=best[0]:
            margin_ties += 1
        key = (penalty,seam)
        if key<best:
            best,winners = key,[]
        if key==best:
            winners.append(g)
    if not winners:
        raise ValueError("No packing")
    info = dict(components=list(map(len,parts)),mutual=[len(mutual(m))//2 for m in costs],
                packings=count,edge_only_cost=raw,edge_only_ties=len(edge_only),
                margin_width=-best[0],margin_ties=margin_ties,cost=best[1],
                final_ties=len(winners))
    return winners,edge_only,info
