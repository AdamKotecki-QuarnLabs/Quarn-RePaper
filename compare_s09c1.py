"""Score a single, frozen permutation. The agent never sees this script or scores."""
import re, json, zipfile,sys
from pathlib import Path
import numpy as np
from PIL import Image
from blind_s09c1 import OUT,sha,verify,index,readstrip
from freeze_s08i import blind,mosaic
from match_s08i import match_page,reference,save
from assess_s08i import observations,localize

def judge(order,key,confident=()):
    if len(order)!=len(key) or sorted(order)!=sorted(key) or len(set(key))!=len(key):
        raise ValueError('Not a permutation')
    joins=list(zip(order,order[1:]))
    true=set(zip(key,key[1:]))
    marked=set(map(tuple,confident))
    if not marked.issubset(joins):
        raise ValueError('Claim outside order')
    start=0
    runs=[]
    for i,pair in enumerate(joins,1):
        if pair not in true:
            runs.append(order[start:i])
            start=i
    runs.append(order[start:])
    return dict(order=order,joins=len(joins),correct=len(true.intersection(joins)),
                exact_positions=sum(x==y for x,y in zip(order,key)),
                longest=max(map(len,runs)),runs=runs,
                wrong=[list(pair) for pair in joins if pair not in true],
                confident=len(marked),confident_correct=len(true.intersection(marked)))

def run(archive,sheets,work):
    verify(archive)
    meta=json.loads((OUT/'manifest.json').read_text())
    perm=meta['position_of_label']
    assert all(sha(sheets/f)==h for f,h in meta['sheets'].items())
    assert sorted(perm)==list(range(1,29))
    answer=json.loads((OUT/'answer.json').read_text())
    raw=(OUT/'response.txt').read_text()
    assert [int(v) for v in re.findall(r'\b\d{1,2}\b',raw.splitlines()[0])]==answer['order']
    assert sha(OUT/'response.txt')==answer['sha256']
    with zipfile.ZipFile(archive) as z:
        doc,keys,ref=list(index(z,'D2'))[1]
        assert doc=='D002'
        samples=[readstrip(z,keys[k-1]) for k in perm]
    order,(image,_,_,_)=blind(samples)
    # Reference position derived independently from ink on the shuffled strips.
    match_page((archive,work,dict(group='D2',doc=doc,order=perm),keys,ref))
    loc,_,_=localize(observations(work/'D2_D002.csv'),len(perm))
    if not all(x is not None for x,_ in loc):
        raise ValueError('Incomplete original alignment')
    key=sorted(range(1,29),key=lambda j:loc[j-1][0])
    assert [perm[j-1] for j in key]==list(range(1,29))
    scores=dict(reference=key,astra=judge(answer['order'],key,answer['confident']),
                repaper=judge([i+1 for i in order],key))
    save(OUT/'positions.csv',[dict(label=k,original_column=key.index(k)+1,
            reference_x=round(x,3),bands=len(rows),astra_column=answer['order'].index(k)+1,
            repaper_column=order.index(k-1)+1) for k,(x,rows) in enumerate(loc,1)])
    (OUT/'results.json').write_text(json.dumps(scores,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        Image.fromarray(reference(z,ref)).save(work/'original.png')
    Image.fromarray(image).save(work/'repaper.png')
    im=mosaic([samples[j-1] for j in answer['order']])[0]
    Image.fromarray(im).save(work/'astra.png')
    print(scores)
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
