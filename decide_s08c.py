"""Frozen S08c rule. A failed extension restores its exact constituent groups."""
from group_s08c import prepare,features
from context_s08b import edge_matrices,scores


def reasons(stats,anchor_only=False):
    failed = []
    if stats["anchor"]<4:
        failed.append("no_base_group")
    if not anchor_only:
        if stats["jump"]>5:
            failed.append("abrupt_seam")
        if stats["mean"]>0.25 and 5*stats["support"]<4*stats["added"]:
            failed.append("low_agreement")
    return failed


def choose(old,full,group_rows,anchor_only=False):
    out,audit,consumed = [],[],set()
    for k,ids,new,stats in group_rows:
        if consumed.intersection(ids):
            raise ValueError("Reused group")
        consumed.update(ids)
        failed = reasons(stats,anchor_only)
        audit.append(dict(index=k,sources=ids,new=new,stats=stats,refused=failed))
        if failed:
            out.extend(old[j] for j in ids)
        else:
            out.append(full[k])
    out.extend(p for j,p in enumerate(old) if j not in consumed)
    return sorted(out,key=len,reverse=True),audit


def reconstruct(images):
    if (images.dtype.name!="uint8" or images.ndim!=3 or len(images)%2 or
            len(images)<4 or min(images.shape[1:])<4):
        raise ValueError("Expected pairs of grayscale tiles, minimum dimension 4 px")
    c = edge_matrices(images)
    d = [next(scores(images,a,(1,))) for a in range(2)]
    old,base,full,links,raw,_ = prepare(c,d)
    groups = features(images,old,full,links,raw,d)
    out,audit = choose(old,full,groups)
    return out,old,audit
