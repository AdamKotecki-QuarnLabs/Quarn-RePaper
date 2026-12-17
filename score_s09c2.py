"""Independent key-based scores for physical hints and simulated shredded scans."""
from plates_s09c2 import OUT,cut,sha
from basket_s09c2 import parse
from shred_s09 import contacts
from collections import defaultdict,Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score
import csv,re,json,sys
from pathlib import Path

def read(f):
    with (OUT/f).open() as fp:return list(csv.DictReader(fp))

def save(name,rows):
    if not rows:return
    with (OUT/name).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def physical(rows):
    by={r['region']:int(r['label']) for r in rows}
    flip={r['id']:int(r['flip']) for r in read('../S08l2/anchors.csv') if r['anchor']=='1' and r['blocked']=='0'}
    sign={by[k]:v^int(rows[by[k]-1]['flip']) for k,v in flip.items()}
    xy={r['id']:(int(r['x']),int(r['y']),int(r['h'])) for r in read('../S08l2/anchors.csv') if r['id'] in flip}
    points={by[r]:v for r,v in xy.items()}
    target=set()
    for axis,file,keys in [('X','lateral',['left','right']),('Y','pairs',['upper','lower'])]:
        for row in read('../S08l2/'+file+'.csv'):
            a,b=[by[row[k][:4]] for k in keys]
            assert a in sign and b in sign
            target.add((axis,a,b))
    assert len(sign)==64 and len(target)==66
    return sign,target,points

def simulated(rows):
    lut={(r['doc'],int(r['piece'])):int(r['label']) for r in rows}
    dirs=defaultdict(Counter)
    for axis,u,v,count in contacts(cut()):
        dirs[min(u,v),max(u,v)][axis.upper(),u,v]+=count
    target=set()
    for counts in dirs.values():
        sizes={d:sum(v for k,v in counts.items() if k[0]==d) for d in 'XY'}
        d=max('XY',key=lambda a:sizes[a])
        (_,a,b),length=max(((k,v) for k,v in counts.items() if k[0]==d),key=lambda p:p[1])
        if length<8:continue
        for doc in sorted({r['doc'] for r in rows}):
            if (doc,a) in lut and (doc,b) in lut:
                target.add((d,lut[doc,a],lut[doc,b]))
    return {int(r['label']):int(r['flip']) for r in rows},target

def score_groups(rows,labels,invalid):
    docs=sorted({r['doc'] for r in rows});names=sorted(set(labels)-{'.'})
    ix=np.array([docs.index(r['doc']) for r in rows])
    col=np.array([names.index(g) if g!='.' else len(names) for g in labels])
    L=len(names);D=len(docs)
    def table(a,b):
        return np.bincount(a*(L+1)+b,minlength=D*(L+1)).reshape(D,L+1)
    def best(M):
        i,j=linear_sum_assignment(M[:,:L],maximize=True)
        return int(M[i,j].sum()),{names[y]:docs[x] for x,y in zip(i,j)}
    M=table(ix,col);count,mapping=best(M)
    assigned=col!=L
    good=np.array([mapping.get(g)==r['doc'] for g,r in zip(labels,rows,strict=True)])
    printed=np.array([int(r['ink'])>=100 for r in rows])
    rng=np.random.default_rng(20261217)
    null=np.array([best(table(rng.permutation(ix[assigned]),col[assigned]))[0] for _ in range(5000)])
    def measure(valid):
        n=int(valid.sum());a=int((assigned&valid).sum());h=int((good&valid).sum())
        return dict(total=n,assigned=a,correct=h,wrong=a-h,refused=n-a,
                    accuracy=round(h/a,5) if a else None,coverage=round(a/n,5) if n else None,
                    yield_correct=round(h/n,5) if n else None)
    output=dict(groups=names,mapping=mapping,bad_rows=invalid,docs=docs,table=M.tolist(),
                all=measure(np.ones(len(ix),bool)),printed=measure(printed),faint=measure(~printed),
                by_doc={d:measure(ix==j) for j,d in enumerate(docs)},
                ari_assigned=round(float(adjusted_rand_score(ix[assigned],col[assigned])),6) if assigned.any() else None,
                chance_hits=[float(v) for v in np.percentile(null,[2.5,50,97.5])],
                majority_hits=int(M[:,:L].sum(1).max()),random_trials=5000)
    return output,good

def edges(text):
    seen=defaultdict(set)
    for line in text.splitlines():
        m=re.match(r'^\s*([XY])\s*:?(.*)$',line)
        if not m:continue
        for a,b in re.findall(r'(-?\d+)\s*:\s*(-?\d+)',m[2].replace('−','-')):
            a,b=int(a),int(b)
            seen[m[1],abs(a),abs(b)].add((int(a<0),int(b<0)))
    return seen

def evaluate(t,rows,seen,groups=None):
    if t=='a':
        sign,target,points=physical(rows)
    else:
        sign,target=simulated(rows)
    directions=defaultdict(set);scores=[]
    for (d,i,j),rot in seen.items():
        valid=i!=j and min(i,j)>=1 and max(i,j)<=len(rows)
        same=valid and (groups is None or (groups[i-1]==groups[j-1]!='.'))
        if valid:
            for a,b in rot:
                directions[i].add(a);directions[j].add(b)
        pair=same and (d,i,j) in target
        correct=pair and rot=={(sign[i],sign[j])}
        checked=i in sign and j in sign
        wrong_far=False
        if t=='a' and checked and not pair:
            x,y,h=points[i];u,v,z=points[j]
            wrong_far=(not (4<u-x<25 and min(y+h,v+z)-max(y,v)>-8)) if d=='X' else (abs(u-x)>9 or abs(y+h-v)>25)
        scores.append(dict(axis=d,first=i,second=j,valid=int(valid),same_group=int(same),
                          turns=' '.join(str(x)+str(y) for x,y in sorted(rot)),
                          in_key=int(checked),pair=int(pair),oriented=int(correct),far=int(wrong_far)))
    save(t+'_pairs.csv',scores)
    def summary(d):
        s=[r for r in scores if r['axis'] in d]
        return dict(target=sum(a in d for a,_,_ in target),proposed=len(s),
                    **{k:sum(r[k] for r in s) for k in ('valid','same_group','in_key','pair','oriented','far')})
    stats={d:summary(d) for d in ('X','Y','XY')}
    stats.update(used=len(directions),with_orientation_key=len(set(directions)&set(sign)),
                 right_turn=sum(v=={sign[i]} for i,v in directions.items() if i in sign),
                 turn_conflict=sum(len(v)>1 for v in directions.values()))
    if groups is not None:
        stats['same_group_target']=sum(groups[i-1]==groups[j-1]!='.' for d,i,j in target)
    return stats

def run(root):
    results={}
    for t in 'abc':
        hashes=json.loads((OUT/(t+'_hashes.json')).read_text())
        assert all(sha(root/('puzzle_'+t)/k)==v for k,v in hashes.items())
        rows=read(t+'_key.csv')
        groups=None
        if t=='c':
            groups,rejected=parse((OUT/'c_response.txt').read_text())
            results['sorting'],good=score_groups(rows,groups,rejected)
            save('sorted.csv',[dict(label=r['label'],doc=r['doc'],group=g,correct=int(b),ink=r['ink'])
                             for r,g,b in zip(rows,groups,good,strict=True)])
        filename='c_joins.txt' if t=='c' else t+'_response.txt'
        if (OUT/filename).exists():
            seen=edges((OUT/filename).read_text())
            results[t]=evaluate(t,rows,seen,groups)
    (OUT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    print(results)
if __name__=='__main__':run(Path(sys.argv[1]))
