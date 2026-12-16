"""Paired test on CUMCM 2013 B, attachment 5. No textual evidence used."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy.spatial.distance import cdist
from duplex_precheck_s06 import parse_table

SEED = 20261216
SHAPE = (11,19)
N = 209
MANIFEST = "06b61d5871982adcc6c63a3e1811e7b5209040fc49746cd4d894ae568a3d9c8c"


def check_key(grids):
    a,b = grids
    if a.shape!=SHAPE or b.shape!=SHAPE or sorted(a.ravel()//2)!=list(range(N)):
        raise ValueError("Invalid grid")
    if not np.array_equal(a^1,b[:,::-1]):
        raise ValueError("Inconsistent mirror")


def read_key(folder,paper):
    from openpyxl import load_workbook
    book = Path(folder)/"3结果呈现.xlsx"
    if hashlib.sha256(book.read_bytes()).hexdigest()!="a37f93f9d6c68366899ec55e86e2b7ce6037bb054e5f38f609d1d6e02b0a1f98":
        raise ValueError("Different workbook")
    sheet = load_workbook(book,read_only=True,data_only=True)
    rows = list(sheet.active.values)
    sheet.close()
    grids = []
    source = Path(paper).read_text(encoding="utf-8")
    for start,title in [(16,"附表三附件5"),(2,"附表四 附件5")]:
        table = parse_table(source,title)
        if start==16:
            if table[4][9] not in ("la","1a"):
                raise ValueError("Unexpected transcription")
            table[4][9] = "1a"
        cells = np.array([r[3:22] for r in rows[start:start+11]])
        def code(x):
            return 2*int(x[:-1])+"ab".index(x[-1])
        values = np.vectorize(code)(cells)
        if not np.array_equal(values,np.vectorize(code)(table)):
            raise ValueError("Independent solutions disagree")
        grids.append(values)
    check_key(grids)
    return grids[0]


def load_images(folder):
    images = []
    manifest = hashlib.sha256()
    for i in range(2*N):
        name = f"{i//2:03}{'ab'[i%2]}.bmp"
        path = Path(folder)/name
        manifest.update((hashlib.sha256(path.read_bytes()).hexdigest()+"  "+name+"\n").encode())
        with Image.open(path) as im:
            if im.mode!="L" or im.size!=(72,180) or im.format!="BMP":
                raise ValueError("Unexpected raster")
            images.append(np.array(im))
    if manifest.hexdigest()!=MANIFEST:
        raise ValueError("Image set mismatch")
    return np.stack(images)


def shuffle(images,seed=SEED):
    rng = np.random.default_rng(seed)
    ids = rng.permutation(N)
    choice = rng.integers(2,size=N)
    order = np.column_stack([2*ids+choice,2*ids+1-choice]).ravel()
    return images[order],np.argsort(order)


def lines(images,axis):
    if axis=="right":
        return images[:,:,-1],images[:,:,0]
    if axis=="down":
        return images[:,-1,:],images[:,0,:]
    raise ValueError("Unknown direction")


def paired_cost(images,axis):
    out,inc = lines(images,axis)
    # Integer distances per same-length edge. Division by edge length and
    # intensity range is unnecessary for sorting and exact ties.
    costs = cdist(out,inc,metric="cityblock")
    flip = np.arange(len(images))^1
    rev = costs[np.ix_(flip,flip)]
    if axis=="right":
        rev = rev.T
    mask = np.arange(len(images))//2
    costs[mask[:,None]==mask] = np.inf
    rev[mask[:,None]==mask] = np.inf
    return costs,rev


def questions(grid,axis):
    if axis=="right":
        return grid[:,:-1].ravel(),grid[:,1:].ravel()
    return grid[:-1,:].ravel(),grid[1:,:].ravel()


def compare(cost,src,dst):
    c = cost[src]
    order = np.argsort(c,axis=1,kind="stable")
    best = order[:,0]
    hit = best==dst
    tie = (c==c.min(1,keepdims=True)).sum(1)
    target_is_min = c[np.arange(len(src)),dst]==c.min(1)
    return dict(hits=int(hit.sum()),piece_hits=int((best//2==dst//2).sum()),
                top5=int((order[:,:5]==dst[:,None]).any(1).sum()),
                ties=int((tie>1).sum()),unique_hits=int((hit&(tie==1)).sum()),
                expected_random_ties=float((target_is_min/tie).sum())),hit


def score(images,grid,blind=False):
    front = np.sort(grid.ravel())
    back = front^1
    result = {}
    events = []
    for axis in ("right","down"):
        a,b = paired_cost(images,axis)
        if not blind:
            a[:,back] = np.inf
            b[:,back] = np.inf
        src,dst = questions(grid,axis)
        rows = {"n":len(src)}
        hits = {}
        for tag,mat in (("front",a),("back",b),("both",a+b)):
            rows[tag],hits[tag] = compare(mat,src,dst)
        out,inc = lines(images,axis)
        def empty(s,t):
            return (out[s].min(1)>=128)&(inc[t].min(1)>=128)
        u,v = (dst^1,src^1) if axis=="right" else (src^1,dst^1)
        blank = empty(src,dst).astype(int)+empty(u,v)
        events.append(np.stack([*hits.values(),blank],axis=1))
        result[axis] = rows
    data = np.vstack(events)
    winner = int(data[:,1].sum()>data[:,0].sum())
    result["total"] = {"n":len(data),"best_single":["front","back"][winner],
                       "fixed":int(((data[:,winner]==0)&(data[:,2]==1)).sum()),
                       "lost":int(((data[:,winner]==1)&(data[:,2]==0)).sum())}
    for method in ("front","back","both"):
        result["total"][method] = {k:round(sum(result[ax][method][k] for ax in ("right","down")),6)
                                   for k in result["down"][method]}
    result["blank"] = {}
    for value in (0,1,2):
        subset = data[data[:,3]==value]
        result["blank"][value] = dict(n=len(subset),front=int(subset[:,0].sum()),
                                       back=int(subset[:,1].sum()),both=int(subset[:,2].sum()))
    result["passes"] = (result["total"]["both"]["hits"]>max(result["total"][m]["hits"] for m in ("front","back"))
                        and all(result[ax]["both"]["hits"]>=max(result[ax][m]["hits"] for m in ("front","back"))
                                for ax in ("right","down")))
    return result


def control(images,grid,observed):
    rng = np.random.default_rng(SEED)
    f = np.sort(grid.ravel())
    mats = []
    for axis in ("right","down"):
        a,b = paired_cost(images,axis)
        src,dst = questions(grid,axis)
        mats.append((a[np.ix_(f,f)],b[np.ix_(f,f)],src//2,dst//2))
    hits = []
    for _ in range(500):
        p = rng.permutation(len(f))
        hits.append(sum(int(((a+b[np.ix_(p,p)])[src].argmin(1)==dst).sum()) for a,b,src,dst in mats))
    return dict(n=len(hits),min=min(hits),max=max(hits),median=float(np.median(hits)),
                at_least_observed=int((np.array(hits)>=observed).sum()))


def run(folder,paper):
    images,inv = shuffle(load_images(folder))
    grid = inv[read_key(folder,paper)]
    known = score(images,grid)
    return dict(shape=SHAPE,pairs=N,unique_images=len({a.tobytes() for a in images}),
                known=known,blind=score(images,grid,True),
                shuffled=control(images,grid,known["total"]["both"]["hits"]))


if __name__=="__main__":
    print(json.dumps(run(*sys.argv[1:]),indent=2))
