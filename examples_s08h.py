"""Render observed two-sided 2x2 substitutions against the hidden source."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from neighbours_s08h import pair,variants
from run_s08h import exact,around,save
from report_s08f import read
from rollback_s07b import canonical
from pools_s08f import whole


def run(source,dest):
    dest=Path(dest)
    dest.mkdir(exist_ok=True,parents=True)
    records=[]
    for path in sorted(Path(source).glob('corners_*.csv')):
        items=[r for r in read(path) if int(r["neither"])==2]
        if not items:
            continue
        x,keys=pair(int(items[0]["template"]),int(items[0]["batch"]))
        for row in items:
            doc,r,c,dx,dy=[int(row[k]) for k in ("doc","row","col","dx","dy")]
            a,b=keys[doc],keys[1-doc]
            edges=exact(x,variants(a,b,r,c,dx,dy)[-1])
            links=around(edges,a,r,c)
            if not all(links[k]==b[r,c] for k in (int(dx>0),2+int(dy>0))):
                raise ValueError("Not a substitution")
            y,z=min(r,r+dy),min(c,c+dx)
            original=a[y:y+2,z:z+2]
            actual=original.copy()
            actual[r-y,c-z]=b[r,c]
            local=[canonical(axis,int(v),int(w)) for axis in (0,1)
                   for v,w in (actual if axis==0 else actual.T)]
            complete=set(local)<=edges
            tag=f"case_{len(records)+1:02}"
            delta=[]
            for side in range(2):
                def view(grid):
                    return whole(x,grid[:,::-1]^1 if side else grid)
                lhs,rhs=view(original),view(actual)
                delta.append(int((lhs!=rhs).sum()))
                if complete:
                    for label,image in (("original",lhs),("actual",rhs)):
                        Image.fromarray(image).save(dest/f"{tag}_{label}_{side}.png")
            records.append(dict(case=tag,**row,complete=int(complete),changed_front=delta[0],
                                changed_back=delta[1]))
    save(dest/"examples.csv",records)


if __name__=="__main__":
    run(*sys.argv[1:])
