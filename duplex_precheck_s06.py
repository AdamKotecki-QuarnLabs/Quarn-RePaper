"""Audit CUMCM 2013 B metadata without claiming any BMP has been retrieved."""
import json
from pathlib import Path
import re
import sys


def parse_table(source, heading):
    table = source.rsplit(heading,1)[1].split("</table>",1)[0]
    rows = [re.findall(r"<td[^>]*>(.*?)</td>",row) for row in table.split("</tr>")[:-1]]
    if len(rows)!=11 or any(len(row)!=19 for row in rows):
        raise ValueError("Unexpected table shape")
    return rows


def audit(tree,source):
    expected = {f"{i:03}{side}.bmp" for i in range(209) for side in "ab"}
    if len(tree)!=418 or {f["path"] for f in tree}!=expected:
        raise ValueError("Incomplete paired index")
    front = parse_table(source,"附表三附件5")
    back = parse_table(source,"附表四 附件5")
    if sorted(int(v[:-1]) for row in back for v in row)!=list(range(209)):
        raise ValueError("Reverse table contains duplicate or missing IDs")
    errors = []
    for r,row in enumerate(front):
        for c,v in enumerate(row):
            other = back[r][18-c]
            if not re.fullmatch(r"[0-9]+[ab]",v) or v[:-1]!=other[:-1] or {v[-1],other[-1]}!={"a","b"}:
                errors.append(dict(row=r+1,col=c+1,front=v,reverse=other))
    return dict(pairs=len(tree)//2,entries=len(tree),blob_sizes=sorted({f["size"] for f in tree}),
                mirrored_pairs=209-len(errors),unresolved=errors,images_verified=0)


if __name__=="__main__":
    print(json.dumps(audit(json.loads(Path(sys.argv[1]).read_text())["tree"],
                           Path(sys.argv[2]).read_text()),indent=2))
