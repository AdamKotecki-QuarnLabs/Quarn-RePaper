"""Partial layouts of anonymous, upright paired fragments. No page count required."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from assemble_s07 import edge_matrices,mirror
from rollback_s07b import proposals,rollback


def supported(edges):
    """Keep only edges with another path between their endpoints."""
    adj = defaultdict(list)
    for k,(_,i,j) in enumerate(edges):
        adj[i//2].append((j//2,k))
        adj[j//2].append((i//2,k))
    out = []
    for k,e in enumerate(edges):
        a,b = e[1]//2,e[2]//2
        seen = {a}
        pending = [a]
        while pending and b not in seen:
            for j,idx in adj[pending.pop()]:
                if idx!=k and j not in seen:
                    seen.add(j)
                    pending.append(j)
        if b in seen:
            out.append(e)
    return out


def layouts(costs):
    n = len(costs[0])//2
    keep,removed,raw = rollback(proposals(costs),n)
    strong = supported(keep)
    _,failed,parts = rollback(strong,n)
    if failed:
        raise ValueError("Inconsistent subset")
    return raw,parts,strong


def picture(images,part):
    h,w = images.shape[-2:]
    rows,cols = 1+max(y for y,x,t in part),1+max(x for y,x,t in part)
    canvas = np.zeros((rows*h,cols*w,2),np.uint8)
    for y,x,t in part:
        tile = canvas[y*h:(y+1)*h,x*w:(x+1)*w]
        tile[:,:,0] = images[t]
        tile[:,:,1] = 255
    return canvas


def export(pairs,dest):
    if (pairs.dtype!=np.uint8 or pairs.ndim!=4 or pairs.shape[1]!=2
            or len(pairs)<2 or min(pairs.shape[-2:])<2):
        raise ValueError("Expected (n,2,height,width) grayscale uint8, n >= 2")
    images = pairs.reshape(-1,*pairs.shape[-2:])
    _,parts,links = layouts(edge_matrices(images))
    folder = Path(dest)
    folder.mkdir(parents=True,exist_ok=False)
    for k,p in enumerate(parts):
        if len(p)<4:
            continue
        for side,view in enumerate((p,mirror(p)),1):
            Image.fromarray(picture(images,view)).save(folder/f"group_{k:04}_side{side}.png")
    audit = dict(status="partial_for_review",shape=list(pairs.shape),links=links,
                 pixel_sha256=[hashlib.sha256(a.tobytes()).hexdigest() for a in images],
                 parts=parts)
    (folder/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    return audit


if __name__=="__main__":
    export(np.load(sys.argv[1],allow_pickle=False),sys.argv[2])
