"""Post-hoc diagnostic: first-neighbor families, one geometry leader per family."""
import argparse,json,hashlib
from pathlib import Path
from wide_s10y import chain_pool,diverse
from loop_s10x import reference,assess

def family_rank(e):
    return {str(i):diverse(chain_pool(e,i,12,3),12) for i in sorted(e)}

def measure(p,ref):
    res={}
    for k in (1,3,6,12):
        rr=[[assess(c,ref) for c in p.get(str(i),[])[:k]] for i in ref]
        res[str(k)]=dict(first=sum(max((x[0] for x in v),default=0) for v in rr),
                         styki=sum(max(map(sum,v),default=0) for v in rr),
                         retained=sum(map(len,rr)))
    return res

def main(repo,work):
    # Derive all family representatives from already frozen edges before key access.
    e={int(i):v for i,v in json.loads((work/'edges.json').read_text()).items()}
    p=family_rank(e);f=work/'family.json';f.write_text(json.dumps(p,indent=2)+'\n')
    (work/'family.sha256').write_text(hashlib.sha256(f.read_bytes()).hexdigest()+'  family.json\n')
    r=reference(repo/'docs/S09h/directions.csv')
    result=measure(p,r)
    (work/'family_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('work',type=Path);p=a.parse_args();main(p.repo,p.work)
