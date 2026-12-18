"""Blind binary verification of proposed substitutions, using archived exact pixels."""
import argparse,random,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
SEED=2026121822
def load(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(folder):
    for line in (folder/'frozen.sha256').read_text().splitlines():
        h,n=line.split();assert digest(folder/n)==h,n
def choice_file(folder,name):
    f=folder/f'{name}.json';assert digest(f)==(folder/f'{name}.sha256').read_text().split()[0]
    return load(f)
def proposals(mapping,choices):
    assert len(choices)==len(mapping)
    by={r['plansza']:r['wybor'] for r in choices};assert set(by)==set(mapping)
    out={}
    for case,r in mapping.items():
        order=r['order']['pair'];label=by[case];assert label in {*order,'żaden','nierozstrzygalne'}
        ix=order.get(label)
        if ix is not None and ix!=0:out[case]=ix
    return out
def render(src,order,neworder,dst):
    with Image.open(src) as a:
        assert a.width%3==0;w=a.width//3;h=a.height
        b=Image.new('RGB',(2*w,h),'white');d=ImageDraw.Draw(b);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
        for j,(letter,ix) in enumerate(neworder.items()):
            old=next(k for k,v in order.items() if v==ix);i=ord(old)-65
            b.paste(a.crop((i*w,38,(i+1)*w,h)),(j*w,38))
            d.text((j*w+10,5),letter,fill='black',font=font)
        b.save(dst)
def generate(ah,out):
    verify(ah);mapping=load(ah/'mapping.json');p=proposals(mapping,choice_file(ah,'pair_choices'))
    rng=random.Random(SEED);cases=sorted(p);rng.shuffle(cases);records={}
    (out/'panels').mkdir(exist_ok=True)
    for i,case in enumerate(cases,1):
        ids=[0,p[case]];rng.shuffle(ids);order={chr(65+j):v for j,v in enumerate(ids)};name=f'{i:02}'
        render(ah/'pair'/f'{case}.png',mapping[case]['order']['pair'],order,out/'panels'/f'{name}.png')
        records[name]=dict(source=case,proposed=p[case],order=order)
    write(out/'mapping.json',records)
    (out/'panels'/'INSTRUKCJA.txt').write_text('Każda plansza pokazuje dwa możliwe styki A/B. Oceń ciągłość widocznych znaków, linii papieru i brzegów. Wybierz A/B tylko przy wystarczających dowodach na przewagę; jeśli brak czytelnego dowodu, odpowiedz nierozstrzygalne lub żaden. Podaj widoczny tekst bez zgadywania, powód i pewność niska/średnia/wysoka. Nie czytaj niczego poza tym folderem.\n')
    files=[out/'mapping.json']+sorted((out/'panels').iterdir())
    (out/'frozen.sha256').write_text(''.join(f'{digest(f)}  {f.relative_to(out)}\n' for f in files))
def decide(row,label):
    assert label in {*row['order'],'żaden','nierozstrzygalne'}
    return row['proposed'] if row['order'].get(label)==row['proposed'] else 0
def assess(ah,out):
    verify(ah);verify(out);m=load(out/'mapping.json');choices=choice_file(out,'choices');by={r['plansza']:r['wybor'] for r in choices};assert len(choices)==len(m) and set(by)==set(m)
    proposed=proposals(load(ah/'mapping.json'),choice_file(ah,'pair_choices'))
    assert {r['source']:r['proposed'] for r in m.values()}==proposed
    audit=load(ah/'audit.json');labels=load(ah/'labels.json');checked={r['source']:dict(panel=k,label=by[k],index=decide(r,by[k])) for k,r in m.items()}
    rows=[]
    for r in audit:
        c=r['case'];p=proposed.get(c,0);v=checked.get(c,dict(index=0))['index'];assert r['choices']['pair']['index'] in (None,p)
        rows.append(dict(case=c,stratum=labels[c],known=r['known'],baseline=r['known'][0],proposal=r['known'][p],verified=r['known'][v],proposal_index=p,verified_index=v,decision=checked.get(c)))
    summary={}
    for label in ('all','recovery','preserve','unknown'):
        rs=[r for r in rows if label=='all' or r['stratum']==label]
        summary[label]=dict(n=len(rs),geometry=sum(r['baseline'] for r in rs),proposal=sum(r['proposal'] for r in rs),verified=sum(r['verified'] for r in rs),changes_proposed=sum(r['proposal_index']!=0 for r in rs),changes_accepted=sum(r['verified_index']!=0 for r in rs))
    write(out/'audit.json',rows);write(out/'summary.json',summary);print(summary)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('ah',type=Path);p.add_argument('out',type=Path);a=p.parse_args();(generate if a.action=='generate' else assess)(a.ah,a.out)
