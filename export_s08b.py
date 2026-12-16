"""Export S08b w1 groups with original links and a SHA-256 per input face."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from assemble_s07 import mirror,edge_matrices
from duplex_s08 import picture,layouts
from context_s08b import extensions,grow


def reconstruct(images,method="w1"):
    _,_,base = layouts(edge_matrices(images))
    if method=="w1":
        parts,links = grow(len(images)//2,base,extensions(images,(1,))[1])
    elif method=="guard":
        from guard_s08b import guarded
        from context_s08b import scores
        parts,links = guarded([next(scores(images,a,(1,))) for a in (0,1)],base)
    else:
        raise ValueError("Unknown method")
    return parts,links,base


def export(pairs,dest,method="w1"):
    if (pairs.dtype!=np.uint8 or pairs.ndim!=4 or pairs.shape[1]!=2
            or len(pairs)<2 or min(pairs.shape[-2:])<2):
        raise ValueError("Expected (n,2,height,width) grayscale uint8, n >= 2")
    images = pairs.reshape(-1,*pairs.shape[-2:])
    parts,links,base = reconstruct(images,method)
    folder = Path(dest)
    folder.mkdir(parents=True,exist_ok=False)
    for k,p in enumerate(parts):
        if len(p)<4:
            continue
        for side,view in enumerate((p,mirror(p)),1):
            Image.fromarray(picture(images,view)).save(folder/f"group_{k:04}_side{side}.png")
    audit = dict(status="partial_for_review",method=method,original_links=base,shape=list(pairs.shape),links=links,
                 pixel_sha256=[hashlib.sha256(a.tobytes()).hexdigest() for a in images],
                 parts=parts)
    (folder/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    return audit


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input")
    cli.add_argument("output")
    cli.add_argument("--method",choices=("w1","guard"),default="w1")
    args = cli.parse_args()
    export(np.load(args.input,allow_pickle=False),args.output,args.method)
