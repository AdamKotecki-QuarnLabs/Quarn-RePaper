"""Paired blinded display of new contact alone vs five-fragment context."""
import argparse,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from reciprocal_s10ab import load,write,digest
from diversity_s10af import verify,pair,edge,evaluator
from groups_s10ad import render
SEED=2026121820
ARMS=('pair','context')
def subset(g):return dict(ids=[g['ids'][g['anchor']],g['ids'][4]],pos=[g['pos'][g['anchor']],g['pos'][4]])
def sample(pred,excluded,n=12):
    rng=random.Random(SEED)
    population=sorted(int(k) for k,v in pred.items() if int(k) not in excluded and len(v['new'])==3 and len({pair(g) for g in v['new']})==3)
    roots=rng.sample(population,min(len(population),n));mapping={}
    for i,k in enumerate(roots,1):
        maps={}
        for arm in ARMS:
            ids=list(range(3));rng.shuffle(ids)
            maps[arm]={chr(65+j):v for j,v in enumerate(ids)}
        mapping[f'{i:02}']=dict(root=k,options=pred[str(k)]['new'],order=maps)
    return mapping,len(population)
def draw(imgs,r,out,case):
    full=[render(imgs,g) for g in r['options']]
    pairs=[render(imgs,subset(g)) for g in r['options']]
    w=max(p.shape[1] for p in full+pairs)+28;h=max(p.shape[0] for p in full+pairs)+60
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    for arm in ARMS:
        c=Image.new('RGB',(w*3,h),'white');d=ImageDraw.Draw(c)
        for j,(letter,ix) in enumerate(r['order'][arm].items()):
            g=r['options'][ix];label=letter
            if arm=='context':label+=' — '+('górny prawy' if g['anchor']==1 else 'dolny prawy')
            d.text((w*j+10,5),label,fill='black',font=font)
            p=(full if arm=='context' else pairs)[ix]
            c.paste(Image.fromarray(p),(w*j+14,38))
        c.save(out/arm/f'{case}.png')
def generate(ae,af,ac,out):
    for p in (ae,af,ac):verify(p)
    pred=load(af/'predictions.json')['physical'];excluded={r['root'] for r in load(ae/'blind_mapping.json').values()};mapping,n=sample(pred,excluded)
    assert len(mapping)==12
    with np.load(ac/'rectified_cv.npz') as z:imgs=[v for i in range(len(z.files)) for a in [z[f'piece{i:03}']] for v in (a,a[::-1,::-1])]
    for arm in ARMS:
        (out/arm).mkdir(exist_ok=True)
        (out/arm/'INSTRUKCJA.txt').write_text('Każda plansza to trzy możliwe połączenia A/B/C. Oceń wyłącznie wiarygodność nowego styku: ciągłość znaków, tekstu, linii i brzegów. '+('Widzisz tylko parę docelową. ' if arm=='pair' else 'Docelowy styk to prawy styk wiersza wskazanego w nagłówku; pozostałe fragmenty mogą dawać kontekst. ')+'Wybierz A/B/C lub nierozstrzygalne/żaden, odczyt widocznego tekstu bez zgadywania, powód, pewność niska/średnia/wysoka. Nie czytaj niczego poza tym folderem.\n')
    for case,r in mapping.items():draw(imgs,r,out,case)
    write(out/'mapping.json',mapping);write(out/'sample.json',dict(population=n,n=len(mapping),seed=SEED))
    files=[out/'mapping.json',out/'sample.json']+[p for arm in ARMS for p in sorted((out/arm).iterdir())]
    (out/'frozen.sha256').write_text(''.join(f'{digest(p)}  {p.relative_to(out)}\n' for p in files))
def audit(repo,src,out):
    verify(out);mapping=load(out/'mapping.json');ev=evaluator(repo,src);choices={}
    for arm in ARMS:
        p=out/f'{arm}_choices.json';assert digest(p)==(out/f'{arm}_choices.sha256').read_text().split()[0]
        rows=load(p);choices[arm]={r['plansza']:r for r in rows};assert len(rows)==len(mapping) and set(choices[arm])==set(mapping)
    records=[]
    for case,r in mapping.items():
        opts=r['options'];hits=[ev(g)['new'] for g in opts];row=dict(case=case,root=r['root'],known=hits,baseline=hits[0],choices={})
        for arm in ARMS:
            c=choices[arm][case]['wybor'];assert c in {*r['order'][arm],'żaden','nierozstrzygalne'}
            ix=r['order'][arm].get(c);row['choices'][arm]=dict(label=c,index=ix,hit=None if ix is None else hits[ix],direction=None if ix is None else edge(opts[ix]))
        records.append(row)
    summary=dict(n=len(records),available=sum(any(r['known']) for r in records),baseline=sum(r['baseline'] for r in records),arms={})
    for arm in ARMS:
        xs=[r['choices'][arm] for r in records];ds={tuple(x['direction']) for x in xs if x['hit']}
        summary['arms'][arm]=dict(chosen=sum(x['index'] is not None for x in xs),confirmed=sum(x['hit']==True for x in xs),directions=len(ds),physical_pairs=len({tuple(sorted(i//2 for i in d)) for d in ds}),available_chosen=sum(any(r['known']) and r['choices'][arm]['index'] is not None for r in records))
    summary['agreement']=sum(r['choices']['pair']['index']==r['choices']['context']['index'] and r['choices']['pair']['index'] is not None for r in records)
    summary['gain']=sum(r['choices']['context']['hit']==True and r['choices']['pair']['hit']!=True for r in records);summary['loss']=sum(r['choices']['pair']['hit']==True and r['choices']['context']['hit']!=True for r in records)
    write(out/'audit.json',records);write(out/'summary.json',summary);print(summary)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action');a.add_argument('paths',nargs='+',type=Path);p=a.parse_args();(generate if p.action=='generate' else audit)(*p.paths)
