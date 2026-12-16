"""Additional group-level diagnostics after the primary S06 analysis."""
import json
import sys
from pathlib import Path
import numpy as np
from control_s05 import groups
from run_s06 import evidence, rank, truth, shuffle_ids, ROOT


def report(scores,ocr,group):
    pages = []
    for path in sorted(Path(ocr).glob(group+"_D*.npy")):
        s = np.load(Path(scores)/path.name,allow_pickle=False)
        rec = np.load(path,allow_pickle=False)
        page = path.stem.split("_")[1]
        (d,i,j),yes,score = evidence(s,rec)
        k = int(yes.sum())
        choices = dict(geo4=np.where(yes)[0],base=rank(score)[:k],
                       ocr=rank(score+rec[:,4])[:k],lex=rank(score+rec[:,4]+rec[:,6])[:k])
        y,_ = truth(shuffle_ids(group,page,s.shape[-1]))
        r = {}
        for name,ids in choices.items():
            pred = np.full_like(y,-1)
            pred[d[ids],i[ids]] = j[ids]
            r[name] = groups(pred,y)
        pages.append(r)
    result = {}
    for method in pages[0]:
        a = np.stack([r[method] for r in pages])
        result[method] = dict(zip(("pieces","groups_ge2","corrupt_groups","pieces_clean_ge2","pieces_clean_ge4"),
                                  map(int,a[:,:5].sum(0))))
        result[method]["median_largest_clean"] = float(np.median(a[:,5]))
    old = json.loads((ROOT/"S05/control.json").read_text())[group]["geo4"]
    if any(v!=old[k] for k,v in result["geo4"].items()):
        raise ValueError("S05 component mismatch")
    for a,b in (("base","geo4"),("ocr","base"),("lex","ocr")):
        gain = np.array([r[a][4]-r[b][4] for r in pages])
        boot = np.random.default_rng(20261216).integers(len(pages),size=(5000,len(pages)))
        result[a+"_vs_"+b] = dict(net_clean_ge4=int(gain.sum()),wins=int((gain>0).sum()),
                                   losses=int((gain<0).sum()),
                                   ci95_mean_per_page=np.quantile(gain[boot].mean(1),[.025,.975]).round(4).tolist())
    return result


if __name__=="__main__":
    print(json.dumps({g:report(*sys.argv[1:],g) for g in ("D3","D2")},indent=2))
