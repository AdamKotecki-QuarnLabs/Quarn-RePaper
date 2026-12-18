"""Audit S10ad blinded decisions after receipt and hashing; partial key only."""
from pathlib import Path
import argparse,csv
from reciprocal_s10ab import load,write,digest,reference,hit
from groups_s10ad import LINKS
from short_s10z import key
def run(repo,src,ad,ae):
    for folder,f in ((ad,'frozen.sha256'),(ae,'blind_choices_ad.sha256')):
        for line in (folder/f).read_text().splitlines():
            h,n=line.split();assert digest(folder/n)==h,n
    choices={i['plansza']:i for i in load(ae/'blind_choices_ad.json')};mapping=load(ad/'blind_mapping.json');tops=load(ad/'top3.json')['physical']
    ref=reference(repo/'docs/S09h/directions.csv');e={int(i):v for i,v in load(src/'edges.json').items()};long={(i,j):l for i,rs in e.items() for j,l,s,r in rs}
    short={key(r) for r in csv.DictReader((repo/'docs/S09e/pairs.csv').open()) if r['axis']=='Y' and r['mode']=='combined'}
    def eval(g):
        if g is None:return dict(long=0,short=0,first=False)
        ids=g['ids'];lh=[bool(hit({'dst':ids[j],'lag':long[ids[i],ids[j]]},ref.get(ids[i],[]))) for i,j in LINKS[:4]]
        sh=[(ids[i],ids[j]^1) in short for i,j in LINKS[4:]]
        return dict(long=sum(lh),short=sum(sh),first=lh[0])
    rows=[]
    for n,r in mapping.items():
        choice=choices[n]['wybor'];baseline=tops[str(r['root'])]['top'][0]
        base=next(k for k,g in r['options'].items() if g==baseline)
        rec=dict(case=n,geometric=base,blind=choice,geometry=eval(baseline),agent=eval(r['options'].get(choice)),all={k:eval(g) for k,g in r['options'].items()})
        rows.append(rec)
    write(ae/'blind_audit_ad.json',rows);print(rows)
if __name__=='__main__':
    a=argparse.ArgumentParser();[a.add_argument(x,type=Path) for x in ('repo','src','ad','ae')];p=a.parse_args();run(p.repo,p.src,p.ad,p.ae)
