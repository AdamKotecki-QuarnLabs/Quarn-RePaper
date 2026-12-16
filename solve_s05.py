"""Anonymous right-neighbour assignment on a complete staggered 4-row grid."""
import numpy as np
from scipy.optimize import linear_sum_assignment


def candidate_mask(scores, k):
    n = scores.shape[-1]
    if scores.shape != (2,n,n) or n%4 or not 1 <= k < n:
        raise ValueError("Invalid shape or list length")
    if not np.isneginf(scores.diagonal(axis1=1,axis2=2)).all() or not np.isfinite(scores[:,~np.eye(n,dtype=bool)]).all():
        raise ValueError("Expected finite off-diagonal scores and no self-loops")
    keep = np.zeros_like(scores, dtype=bool)
    np.put_along_axis(keep, np.argsort(-scores, kind="stable")[:,:,:k], True, axis=2)
    return keep


def reinforce(scores, keep):
    w = np.exp(np.where(keep, scores, -np.inf))
    w /= np.sqrt((1+w.sum(1,keepdims=True))*(1+w.sum(2,keepdims=True)))
    w = np.where(w[0] >= w[1], w[0], 0), np.where(w[1] > w[0], w[1], 0)
    # A rhombus has two paths from the leftmost to the rightmost tile.
    # Exclude returns. The two middle nodes differ by disjoint edge masks.
    a, b = w
    ab, ba = a @ b, b @ a
    np.fill_diagonal(ab, 0)
    np.fill_diagonal(ba, 0)
    support = np.stack([ba @ b.T + b.T @ ab, ab @ a.T + a.T @ ba])
    return scores + np.log1p(100*support)


def assign(scores, keep):
    n = scores.shape[-1]
    cols = n//4
    out = np.full((2,n), -1, dtype=int)
    for d, missing in enumerate((cols//2, (cols-1)//2)):
        vacancies = 4+missing
        # Lexicographic preference: fill grid vacancies, then maximise
        # real link count, then link score. -inf prohibits unlisted links.
        unit = 1+2*n*np.abs(scores[d][keep[d]]).max()
        dummy = np.full((n,n), -unit)
        dummy[:, :vacancies] = unit
        values = np.hstack([np.where(keep[d], scores[d], -np.inf), dummy])
        row, target = linear_sum_assignment(values, maximize=True)
        out[d,row] = np.where(target < n, target, -1)
    return out


def fits(points, cols):
    xs, ys = zip(*points)
    xmax, ymax = cols-1-max(xs), 7-max(ys)
    xmin, ymin = -min(xs), -min(ys)
    return (xmin <= xmax and ymin <= ymax and
            (xmin < xmax or ymin < ymax or (xmin-ymin)%2 == 0))


def consistent(pred, scores):
    """Enforce relative coordinates within each group. No cross-group packing."""
    n = pred.shape[1]
    groups = [{i:(0,0)} for i in range(n)]
    out = np.full_like(pred, -1)
    edges = [(-scores[d,i,j], int(d), int(i), int(j))
             for (d,i),j in np.ndenumerate(pred) if j>=0]
    for _, d, i, j in sorted(edges):
        g, h = groups[i], groups[j]
        x, y = g[i]
        dx, dy = x+1-h[j][0], y+2*d-1-h[j][1]
        if g is h:
            if dx or dy:
                continue
        else:
            both = {**g, **{a:(u+dx,v+dy) for a,(u,v) in h.items()}}
            if len(set(both.values())) != len(both) or not fits(both.values(),n//4):
                continue
            for a in both:
                groups[a] = both
        out[d,i] = j
    return out


def solve(scores,k):
    keep = candidate_mask(scores,k)
    boosted = reinforce(scores,keep)
    joint = assign(boosted,keep)
    geo = consistent(joint,boosted)
    d, i = np.indices(geo.shape)
    safe = np.where((geo>=0) & (scores[d,i,geo]>=0) &
                    (scores.argmax(axis=1)[d,geo]==i),geo,-1)
    return dict(plain=assign(scores,keep), joint=joint, geo=geo, strict=safe)
