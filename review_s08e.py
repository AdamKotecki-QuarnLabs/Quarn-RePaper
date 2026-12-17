"""Rank every exported S08c group using anonymous images only."""
import hashlib
import numpy as np
from context_s08b import bands
from faces_s08d import reverse, votes
from group_s08c import contacts
from measure_s08 import visible

METHODS = ("similarity", "vote", "ink", "combined", "largest")


def contrast(a, b):
    x = np.maximum(0,a-np.median(a))/255.
    y = np.maximum(0,b-np.median(b))/255.
    return float(x @ y)


def evidence(images, parts, soft=False):
    edges = contacts(parts)
    oriented = edges | {reverse(e) for e in edges}
    support = votes(images, oriented)
    observations = {}
    for axis in (0, 1):
        a,b = bands(images,axis,1)
        for e in oriented:
            if e[0] != axis:
                continue
            _,i,j = e
            n = (contrast(a[i],b[j]) if soft else int(((a[i]>127) & (b[j]>127)).sum()))
            flag,similarity = support[e]
            observations[e] = (similarity,flag,n)
    return {e:(observations[e],observations[reverse(e)]) for e in sorted(edges)}


def strength(pair, method):
    if method not in METHODS[:-1]:
        raise ValueError(method)
    return round(sum(s * ((1+int(v==1)) if method in ("vote","combined") else 1)
                     * (n/(n+4) if method in ("ink","combined") else 1)
                     for s,v,n in pair),10)


def bottleneck(part, edges, values, method):
    """Minimum support needed to span this layout, plus one witness edge."""
    parent = {t//2:t//2 for _,_,t in part}
    count = len(parent)
    if count!=len(part) or count<2:
        raise ValueError("Invalid group")
    def root(a):
        while parent[a]!=a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for negative,e in sorted((-strength(values[e],method),e) for e in edges):
        _,i,j = e
        a,b = root(i//2),root(j//2)
        if a!=b:
            parent[a] = b
            count -= 1
            if count==1:
                return -negative,e
    raise ValueError("Disconnected layout")


def describe(images, parts, soft=False):
    groups = {k:p for k,p in enumerate(parts) if len(p)>=4}
    details = evidence(images,groups.values(),soft)
    result = []
    for k,part in groups.items():
        edges = visible(part)
        tiles = sorted(t//2 for _,_,t in part)
        tie = hashlib.sha256(str(tiles).encode()).hexdigest()
        row = dict(index=k,size=len(part),tie=tie,largest=-len(part))
        for method in METHODS[:-1]:
            row[method],edge = bottleneck(part,edges,details,method)
        row.update(witness=edge,faces=details[edge])
        result.append(row)
    return result


def ranked(rows, method="combined"):
    if method not in METHODS:
        raise ValueError(method)
    return sorted(rows,key=lambda r:(r[method],r["tie"]))
