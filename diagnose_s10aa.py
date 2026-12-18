"""Post-hoc partial-reference audit of changed physical cycle proposals."""
import argparse,csv,json
from pathlib import Path
from cycle_s10aa import rankrows
from loop_s10x import reference
from short_s10z import key

def main(repo,w):
    p=json.loads((w/'predictions.json').read_text())['physical'];g=json.loads((w/'geometry.json').read_text());h,d=g['h'],g['d']
    ref=reference(repo/'docs/S09h/directions.csv')
    short={key(r) for r in csv.DictReader(open(repo/'docs/S09e/pairs.csv')) if r['mode']=='combined' and r['axis']=='Y'}
    def hit(a,b,l):
        return any(j==b and abs(y-l)*.21<=6.0002 for j,y in ref.get(a,[]))
    def witness(a,b,l,z):
        if not z:return None
        c,D,err,*_=z;yc=d[a]+d[c^1]-h[c^1];yd=l+d[b]+d[D^1]-h[D^1]
        return dict(upper_known=hit(a,b,l),lower_known_at_implied_lag=hit(c,D,yd-yc),
                    tip_ac_known=(a,c^1) in short,tip_bd_known=(b,D^1) in short,residual=err)
    rows=[]
    for i,rs in ref.items():
        a=p[str(i)];b=rankrows(a,1)[0];r=a[0]
        if b['dst']==r['dst']:continue
        rows.append(dict(root=i,old=r['dst'],new=b['dst'],old_confirmed=hit(i,r['dst'],r['lag']),new_confirmed=hit(i,b['dst'],b['lag']),
                         below=witness(i,b['dst'],b['lag'],b['below']),
                         above=witness(b['dst']^1,i^1,b['lag']+h[b['dst']]-h[i],b['above'])))
    (w/'witness_diagnostic.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('work',type=Path);p=a.parse_args();main(p.repo,p.work)
