"""Lossless partial reconstructions with source maps and per-extension rejection reasons."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from assemble_s07 import mirror
from duplex_s08 import picture
from decide_s08c import reconstruct


def export(pairs,dest):
    if pairs.ndim!=4 or pairs.shape[1]!=2:
        raise ValueError("Expected (n,2,h,w) array")
    x = pairs.reshape(2*len(pairs),*pairs.shape[2:])
    out,base,audit = reconstruct(x)
    folder = Path(dest)
    folder.mkdir(parents=True,exist_ok=False)
    for k,p in enumerate(out):
        if len(p)<4:
            continue
        for side,view in enumerate((p,mirror(p)),1):
            Image.fromarray(picture(x,view)).save(folder/f"group_{k:04}_side{side}.png")
    result = dict(status="partial_for_review",method="group_s08c",shape=list(pairs.shape),
                  pixel_sha256=[hashlib.sha256(a.tobytes()).hexdigest() for a in x],
                  original=base,parts=out,decisions=audit)
    (folder/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input")
    cli.add_argument("output")
    args = cli.parse_args()
    export(np.load(args.input,allow_pickle=False),args.output)
