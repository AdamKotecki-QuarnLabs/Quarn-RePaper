"""Post-hoc count of dark pixels on correctly grouped pieces, not an OCR score."""
from score_s09c2 import read,OUT,save
from freeze_s08i import index,verify
from match_s08i import reference
from plates_s09c2 import cut
import numpy as np
from pathlib import Path
import zipfile,sys
def run(archive):
    verify(archive)
    labels=cut()
    rows=read('c_key.csv');s=read('sorted.csv')
    stats=[]
    with zipfile.ZipFile(archive) as z:
        for doc,_,path in list(index(z,'D2'))[:3]:
            img=reference(z,path)
            for threshold in (100,150,200):
                areas=np.bincount(labels[img<threshold],minlength=int(labels.max()+1))
                count=dict(correct=0,wrong=0,abstain=0)
                for r,t in zip(rows,s,strict=True):
                    if doc!=r['doc']:continue
                    k=int(r['piece'])
                    if threshold==150:assert int(r['ink'])==int(areas[k])
                    tag='abstain' if t['group']=='.' else 'correct' if t['correct']=='1' else 'wrong'
                    count[tag]+=int(areas[k])
                stats.append(dict(doc=doc,threshold=threshold,total=int(areas.sum()),present=sum(count.values()),**count))
    for threshold in (100,150,200):
        sample=[r for r in stats if r['threshold']==threshold]
        stats.append(dict(doc='all',threshold=threshold,**{k:sum(r[k] for r in sample) for k in ('total','present','correct','wrong','abstain')}))
    for r in stats:
        r.update(of_present=round(r['correct']/r['present'],6),of_original=round(r['correct']/r['total'],6))
    save(OUT/'dark.csv',stats)
if __name__=='__main__':run(Path(sys.argv[1]))
