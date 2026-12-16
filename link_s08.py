"""Link upright physical strip masks, without the dataset, labels or page counts."""
import hashlib
import io
import json
from pathlib import Path
import sys
import numpy as np
from run_s02 import profiles
from strips_s08 import chains,matrix


def link(paths):
    rows,items = [],[]
    for path in paths:
        raw = path.read_bytes()
        m = np.load(io.BytesIO(raw),allow_pickle=False)
        if not isinstance(m,np.ndarray) or m.ndim!=2 or not np.isin(m,[0,1,255]).all():
            raise ValueError("Binary strip mask required")
        p = profiles(m,np.full(m.shape,255,dtype=np.uint8))[:,0]
        start = (p.shape[1]-600)//2
        if start<0:
            raise ValueError("Short mask")
        rows.append(p[:,start:start+600])
        items.append(dict(file=path.name,sha256=hashlib.sha256(raw).hexdigest()))
    if len(rows)<2:
        raise ValueError("At least two masks required")
    s = matrix(np.stack(rows))
    sequences = [[t//2 for _,_,t in part] for part in chains(s,0.5)]
    return dict(status="partial_for_review",sources=items,chains=sequences,
                links=[dict(left=i,right=j,correlation=float(s[i,j]))
                       for part in sequences for i,j in zip(part,part[1:])])


if __name__=="__main__":
    result = link(sorted(Path(sys.argv[1]).glob("*.npy")))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
