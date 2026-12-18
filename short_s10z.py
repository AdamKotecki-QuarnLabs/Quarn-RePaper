"""Diagnostic reciprocal shortlist on frozen short-end rankings, no lag claim."""
import argparse,csv,hashlib,json
from pathlib import Path

def key(r):
    i=2*(int(r['src'])-1)+int(r['side']=='T')
    j=2*(int(r['dst'])-1)+(i%2^1^int(r['turn']))
    return i,j

def load_edges(path):
    out={}
    for r in csv.DictReader(open(path)):
        if r['side'] not in 'BT':continue
        i,j=key(r);out.setdefault(i,[]).append((j,int(r['side_rank'])))
    return {i:[j for j,k in sorted(v,key=lambda a:a[1])] for i,v in out.items()}

def generate(e):
    p={}
    for i,opts in e.items():
        p[i]={'plain':opts,'r3':[j for j in opts if i in e.get(j,[])[:3]],
              'r5':[j for j in opts if i in e.get(j,[])[:5]]}
    return p

def evaluate(p,ref):
    out={}
    for name in ('plain','r3','r5'):
        counts=dict(root=len(p),proposed=sum(bool(v[name]) for v in p.values()),
                    known_directions=len(ref),first=0,oracle=0)
        for i,j in ref:
            a=p.get(i,{}).get(name,[])
            counts['first']+=int(bool(a) and a[0]==j)
            counts['oracle']+=int(j in a)
        out[name]=counts
    return out

def main(repo,out):
    e=load_edges(repo/'docs/S09e/auto.csv');p=generate(e)
    dest=out/'short_pred.json';dest.write_text(json.dumps(p,indent=2)+'\n')
    (out/'short_frozen.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  short_pred.json\n')
    ref=[key(r) for r in csv.DictReader(open(repo/'docs/S09e/pairs.csv')) if r['mode']=='combined' and r['axis']=='Y']
    assert len(ref)==54
    v=evaluate(p,ref);(out/'short_results.json').write_text(json.dumps(v,indent=2)+'\n');print(v)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('out',type=Path);p=a.parse_args();main(p.repo,p.out)
