"""Exploratory controls after evaluation; do not treat as preregistered."""
from contrast_s09o import *
from context_s09e import write
def run(folder,work):
    b=engine(folder);cases=load(work/'cases.json')
    rows={int(r['seed']):r for r in read(ROOT/'S09o/roots.csv') if r['arm']=='contrast'}
    result=[]
    for r in cases:
        k=r['seed']+1;a,c=r['top'],r['alt'];x,y=diff(b,a,c)
        nx=sum(e[2]=='X' for e in edges(b,a));ny=sum(e[2]=='X' for e in edges(b,c));z=rows[k]
        pick='alt' if ny>nx else 'top'
        result.append(dict(seed=k,top_X=nx,alt_X=ny,top_diff=len(x),alt_diff=len(y),terra=z['choice'],more_X=pick,more_X_known=z[pick+'_known'],always_alt_known=z['alt_known'],agree=pick==z['choice']))
    write(ROOT/'S09o/posthoc.csv',result)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
