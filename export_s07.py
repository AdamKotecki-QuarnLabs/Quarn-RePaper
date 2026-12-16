"""Export unlabelled face pair predictions, pixel sources and placement hashes."""
from pathlib import Path
import csv
import sys
import hashlib
import numpy as np
from PIL import Image
from assemble_s07 import assemble,render,edge_matrices,components
from run_s07 import load_images,shuffle,SHAPE


def export(folder,dest):
    dest = Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    originals = load_images(folder)
    images,inv = shuffle(originals)
    predictions,_,info = assemble(images)
    if len(predictions)!=1:
        raise ValueError("Ambiguous page, not exporting")
    ids = np.argsort(inv)
    grid = predictions[0]
    # Label the first output by lexicographic file ID only after assembly.
    if ids[grid].tolist()>ids[grid[:,::-1]^1].tolist():
        grid = grid[:,::-1]^1
    parts = components(edge_matrices(images))
    labels = {i//2:k for k,p in enumerate(parts) for r,c,i in p}
    with (dest/"map.csv").open("w") as f:
        out = csv.writer(f,lineterminator="\n")
        out.writerow(["side","row","col","source","group","sha256"])
        for side,placement in enumerate([grid,grid[:,::-1]^1],1):
            page = render(images,placement)
            Image.fromarray(page).save(dest/f"side{side}.png")
            for (r,c),i in np.ndenumerate(placement):
                n = ids[i]
                name = f"{n//2:03}{'ab'[n%2]}.bmp"
                digest = hashlib.sha256((Path(folder)/name).read_bytes()).hexdigest()
                out.writerow([side,r+1,c+1,name,labels[i//2]+1,digest])
    print("Pair placements",info["final_ties"],"after global mirror equivalence")


if __name__=="__main__":
    export(*sys.argv[1:])
