"""Retrospective gate comparison; never used to generate or tune predictions."""
import argparse
from pathlib import Path
from reciprocal_s10ab import load,write,digest
def run(aj,ah):
    h,n=(aj/'frozen.sha256').read_text().split();assert digest(aj/n)==h
    a=load(aj/'diagnostic.json');k=load(ah/'audit.json');p=load(aj/n)
    assert len(a)==len(k)
    out={}
    for m in a[0]['options'][0]:
        n=gain=loss=0
        for r,s in zip(a,k):
            assert r['case']==s['case'];i=s['choices']['pair']['index']
            if i and r['options'][i][m]>r['options'][0][m]:
                n+=1;gain+=int(s['known'][i] and not s['baseline']);loss+=int(s['baseline'] and not s['known'][i])
        out[m]={'accepted':n,'gain':gain,'loss':loss,'confirmed':sum(s['baseline'] for s in k)+gain-loss}
    r={'all_positive_margin':{f:sum(g['evidence']['margin'][f]>0 for rs in p.values() for g in rs if g['evidence'] and g['evidence']['margin'][f] is not None) for f in ['line','ink','contour','equal']},'posthoc_ah_gate':out}
    assert r==load(aj/'exploratory.json')
    print(r)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('aj',type=Path);a.add_argument('ah',type=Path);p=a.parse_args();run(p.aj,p.ah)
