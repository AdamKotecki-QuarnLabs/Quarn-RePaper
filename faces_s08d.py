"""Refine S08c within its geometry. Only anonymous pixels enter the votes."""
import numpy as np
from assemble_s07 import normalize
from context_s08b import bands
from decide_s08c import reconstruct as previous
from group_s08c import contacts
from measure_s08 import visible

MODES = ("both", "paths", "blank")


def reverse(edge):
    a, i, j = edge
    return (a, i ^ 1, j ^ 1) if a else (a, j ^ 1, i ^ 1)


def votes(images, edges):
    """0 means blank, -1 means no confirmation, 1 means unique mutual best."""
    result = {}
    for axis in (0, 1):
        wanted = sorted(e for e in edges if e[0] == axis)
        if not wanted:
            continue
        a, b = bands(images, axis, 1)
        aa, bb = (a*a).sum(1), (b*b).sum(1)
        score = 2*(a @ b.T)
        energy = aa[:, None]+bb[None, :]
        np.divide(score, energy, out=score, where=energy > 0)
        np.round(score, 10, out=score)
        for i in (0, 1):
            for j in (0, 1):
                np.fill_diagonal(score[i::2, j::2], -1)
        left, right = score.argmax(1), score.argmax(0)
        for e in wanted:
            _, i, j = e
            value = score[i, j]
            match = (value > 0 and left[i] == j and right[j] == i
                     and (score[i] == value).sum() == 1
                     and (score[:, j] == value).sum() == 1)
            result[e] = (0 if energy[i, j] == 0 else (1 if match else -1),
                         round(float(value), 8))
    return result


def components(nodes, links):
    adj = {n: set() for n in nodes}
    for i, j in links:
        if i in adj and j in adj:
            adj[i].add(j)
            adj[j].add(i)
    unseen = set(nodes)
    while unseen:
        start = min(unseen)
        found, todo = {start}, [start]
        while todo:
            more = adj[todo.pop()] - found
            found.update(more)
            todo.extend(more)
        unseen -= found
        yield found


def blocks(nodes, links, mode):
    if mode not in (*MODES, "either"):
        raise ValueError(mode)
    if mode == "paths":
        graphs = [[(i,j) for i,j,x,y in links if flag(x,y)]
                  for flag in (lambda x,y: x == 1, lambda x,y: y == 1)]
    else:
        graphs = [[(i,j) for i,j,x,y in links
                   if x+y == 2 or (mode == "blank" and x+y == 1)
                   or (mode == "either" and 1 in (x,y))]]
    pending = [nodes]
    while pending:
        part = pending.pop()
        for graph in graphs:
            split = list(components(part, graph))
            if len(split) > 1:
                pending.extend(reversed(split))
                break
        else:
            yield part


def refine(images, old, picked, modes=MODES):
    by_tile = {t//2: k for k,p in enumerate(old) for r,c,t in p}
    base, current = contacts(old), contacts(picked)
    if not base <= current:
        raise ValueError("S08 edges missing")
    new = current - base
    vote = votes(images, new | {reverse(e) for e in new})
    evidence = {e: (vote[e], vote[reverse(e)]) for e in sorted(new)}
    outputs = {m: [] for m in modes}
    for part in picked:
        ids = {by_tile[t//2] for r,c,t in part}
        if len(ids) == 1:
            for out in outputs.values():
                out.append(part)
            continue
        # A canonical edge may face the back of this particular layout.
        faces = {t for r,c,t in part}
        links = []
        for edge in sorted(visible(part)-base):
            _, i, j = edge
            x, y = evidence[edge]
            if i not in faces:
                x, y = y, x
            links.append((by_tile[i//2], by_tile[j//2], x[0], y[0]))
        for mode, out in outputs.items():
            for block in blocks(ids, links, mode):
                if len(block) == 1 or max(len(old[k]) for k in block) < 4:
                    out.extend(old[k] for k in sorted(block))
                else:
                    out.append(normalize([(r,c,t) for r,c,t in part if by_tile[t//2] in block]))
    for out in outputs.values():
        out.sort(key=len, reverse=True)
        if not base <= contacts(out) <= current:
            raise ValueError("Invalid refinement")
    return outputs, evidence


def reconstruct(images, mode="both"):
    picked, old, audit = previous(images)
    outputs, evidence = refine(images, old, picked, (mode,))
    kept = contacts(outputs[mode])
    details = [dict(edge=e, faces=v, kept=e in kept) for e,v in evidence.items()]
    return outputs[mode], old, dict(mode=mode, s08c=audit, votes=details)
