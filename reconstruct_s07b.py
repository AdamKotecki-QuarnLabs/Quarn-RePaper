"""Anonymous duplex reconstruction for one complete 11 by 19 page.

Input: uint8 grayscale .npy with shape (209,2,height,width).
The first axis indexes anonymous pieces, the second is arbitrary within each
pair. Upright images only. No labels or page IDs are used.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from assemble_s07 import edge_matrices,render
from rollback_s07b import proposals,rollback,pack
from veto_s07b import white_frame,min_change
from run_s07 import N
from blocks_s07b import block_change


def reconstruct(pairs):
    if (pairs.dtype!=np.uint8 or pairs.ndim!=4 or pairs.shape[:2]!=(N,2)
            or min(pairs.shape[-2:])<2):
        raise ValueError("Expected (209,2,height,width) grayscale uint8")
    images = pairs.reshape(2*N,*pairs.shape[-2:])
    costs = edge_matrices(images)
    accepted,removed,parts = rollback(proposals(costs),N)
    grid,status = pack(images,costs,parts)
    delta = block_delta = None
    if grid is not None:
        delta = min_change(grid,costs,white_frame(images))
        if delta<=0:
            status = "unstable"
            grid = None
        else:
            block_delta = block_change(grid,images)
            if block_delta<=0:
                status = "unstable_block"
                grid = None
            else:
                status = "candidate_for_review"
    audit = dict(status=status,minimum_change=delta,block_change=block_delta,shape=list(pairs.shape),
                 pixel_sha256=[hashlib.sha256(a.tobytes()).hexdigest() for a in images],
                 accepted=accepted,rejected=[[*e,r] for e,r in removed.items()],
                 partial_groups=parts,placement=grid.tolist() if grid is not None else None)
    return grid,audit


def export(pairs,dest):
    dest = Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    grid,audit = reconstruct(pairs)
    (dest/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    if grid is not None:
        images = pairs.reshape(2*N,*pairs.shape[-2:])
        for n,g in enumerate((grid,grid[:,::-1]^1),1):
            Image.fromarray(render(images,g)).save(dest/f"side{n}.png")
    return audit["status"]


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paired_npy")
    cli.add_argument("new_folder")
    args = cli.parse_args()
    print(export(np.load(args.paired_npy,allow_pickle=False),args.new_folder))
