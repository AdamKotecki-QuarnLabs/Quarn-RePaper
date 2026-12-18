"""Physical strip stress test, no page/position labels in solver."""
import argparse, csv, io, json, zipfile, hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from run_s02 import profiles, scores

def propose(features, mode, minimum, margin):
    n=len(features)
    # Each strip has two views, original and 180 degree rotated.
    mat=scores([f for pair in features for f in pair])[mode]
    # Endpoints index 2*i+side (0=left in input, 1=right). A relative
    # orientation is determined by the two endpoint sides. Symmetric average
    # of the same contact viewed in global reverse orientation.
    s=np.full((2*n,2*n), -np.inf)
    for a in range(2*n):
        i,p=divmod(a,2)
        for b in range(a+1,2*n):
            j,q=divmod(b,2)
            if i==j: continue
            v=(mat[2*i+1-p,2*j+q]+mat[2*j+1-q,2*i+p])/2
            s[a,b]=s[b,a]=v
    rank=np.argsort(-s,axis=1)
    first, second=rank[:,0],rank[:,1]
    sel=[]
    for a,b in enumerate(first):
        if a>=b or first[b]!=a: continue
        v=s[a,b]; gap=min(v-s[a,second[a]],v-s[b,second[b]])
        if v>=minimum and gap>margin: sel.append((float(v),int(a),int(b)))
    parent=list(range(n))
    def root(i):
        while parent[i]!=i: i=parent[i]
        return i
    result=[]
    for v,a,b in sorted(sel,reverse=True):
        x,y=root(a//2),root(b//2)
        if x==y: continue
        parent[x]=y
        result.append((a,b,round(v,7)))
    return result

def expected(key):
    # key is (original ordinal, was rotated)
    by_number={idx:(i,r) for i,(idx,r) in enumerate(key)}
    return {tuple(sorted((2*i+(1-r),2*j+t))) for idx,(i,r) in by_number.items()
            if idx+1 in by_number for j,t in [by_number[idx+1]]}

def run(archive,out):
    out.mkdir(parents=True,exist_ok=True)
    data=[]
    with zipfile.ZipFile(archive) as z:
        for i,k in enumerate(sorted(x for x in z.namelist() if x.startswith('D2/strips/') and x.endswith('.jpeg'))):
            m=np.array(Image.open(io.BytesIO(z.read('D2/masks/'+Path(k).stem+'.png'))))>0
            g=np.array(Image.open(io.BytesIO(z.read(k))).convert('L'))
            data.append((m,g))
    assert len(data)==26
    pred=[]; keys={}
    for missing in (0,3,6,10):
        for trial in range(12):
            rng=np.random.default_rng(2026121800+100*missing+trial)
            ids=rng.permutation(len(data))[:len(data)-missing]
            rot=rng.integers(0,2,len(ids))
            key=[(int(i),int(r)) for i,r in zip(ids,rot)]
            features=[]
            for i,r in key:
                m,g=data[i]
                if r: m,g=m[::-1,::-1],g[::-1,::-1]
                features.append((profiles(m,g),profiles(m[::-1,::-1],g[::-1,::-1])))
            name=f'{missing}-{trial}'
            keys[name]=key
            for mode in ('shape','ink','combined'):
                for gate,minimum,margin in [('mutual',-1,0),('moderate',.35,.05),('strict',.5,.1)]:
                    links=propose(features,mode,minimum,margin)
                    pred.append(dict(case=name,missing=missing,mode=mode,gate=gate,links=links))
    p=out/'predictions.json'
    p.write_text(json.dumps(pred,separators=(',',':'))+'\n')
    (out/'frozen.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  predictions.json\n')
    (out/'key.json').write_text(json.dumps(keys,separators=(',',':'))+'\n')
    return evaluate(out)

def evaluate(out):
    p=out/'predictions.json'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(out/'frozen.sha256').read_text().split()[0]
    keys=json.loads((out/'key.json').read_text())
    rows=[]
    for row in json.loads(p.read_text()):
        truth=expected(keys[row['case']])
        predicted={tuple(sorted((a,b))) for a,b,v in row['links']}
        assert len(predicted)==len(row['links'])
        endpoints={a for pair in truth for a in pair}
        rows.append(dict(case=row['case'],missing=row['missing'],mode=row['mode'],gate=row['gate'],available=len(truth),correct=len(predicted&truth),wrong=len(predicted-truth),gap_wrong=sum(a not in endpoints or b not in endpoints for a,b in predicted-truth)))
    with (out/'trials.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    totals=[]
    for missing in (0,3,6,10):
        for mode in ('shape','ink','combined'):
            for gate in ('mutual','moderate','strict'):
                rr=[r for r in rows if (r['missing'],r['mode'],r['gate'])==(missing,mode,gate)]
                totals.append(dict(missing=missing,mode=mode,gate=gate,**{k:sum(r[k] for r in rr) for k in ('available','correct','wrong','gap_wrong')}))
    (out/'results.json').write_text(json.dumps(totals,indent=2)+'\n')
    return totals
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    run(a.archive,a.out)
