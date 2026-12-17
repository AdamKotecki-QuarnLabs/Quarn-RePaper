"""Offline, blind piece identification and independent scoring for tray_s09b output."""
from pathlib import Path
import base64,csv,hashlib,json,re,sys

def inputs(root):
    meta=json.loads((root/'tray.json').read_text())
    data={}
    for face,key in [('A','A_positions'),('B','B_positions_in_A_coords')]:
        for i in meta[key]:
            k=f'{face}_{int(i):04d}'
            data[k]=(root/(k+'.png')).read_bytes()
    if not data:
        raise ValueError('Brak wykrytych fragmentów.')
    digest=hashlib.sha256()
    for k,v in sorted(data.items()):
        digest.update((k+hashlib.sha256(v).hexdigest()).encode())
    digest.update((root/'pairs.csv').read_bytes())
    tag=digest.hexdigest()
    keys=sorted(data,key=lambda k:hashlib.sha256((tag+k).encode()).digest())
    return tag,keys,data

def prepare(root):
    tag,keys,data=inputs(root)
    images=[base64.b64encode(data[k]).decode() for k in keys]
    template=Path(__file__).with_name('tray_s09c.html').read_text()
    page=template.replace('/*IMAGES*/[]',json.dumps(images)).replace('BATCHID',tag)
    with (root/'kontrola.html').open('x',encoding='utf-8') as f:
        f.write(page)

def evaluate(root,path):
    tag,keys,data=inputs(root)
    key=json.loads(path.read_text(encoding='utf-8'))
    values=key['labels']
    if tag!=key['batch'] or not isinstance(values,list) or len(values)!=len(keys):
        raise ValueError('Klucz pochodzi z innej partii lub ma błędną długość.')
    ids={}
    for name,val in zip(keys,values):
        if not isinstance(val,str) or not re.fullmatch(r'[A-Z0-9_-]{1,24}|[?*]',val):
            raise ValueError('Niekompletny klucz albo błędne oznaczenia.')
        ids[name]=val
    valid={}
    for face in 'AB':
        v=[val for name,val in ids.items() if name[0]==face and val not in ('?','*')]
        if len(set(v))!=len(v):
            raise ValueError('Powtórzony identyfikator na tej samej stronie. Sprawdź klucz.')
        valid[face]=set(v)
    totals=dict(batch=tag,components=len(ids),unknown=values.count('?'),segmentation=values.count('*'),
                verifiable_pairs=len(valid['A']&valid['B']),correct=0,wrong=0,unverified=0)
    with (root/'pairs.csv').open() as f:
        candidates=[r for r in csv.DictReader(f) if r['decision']=='candidate']
    for side in ('a','b'):
        if len(set(r[side] for r in candidates))!=len(candidates):
            raise ValueError('Powtórzona propozycja.')
    for r in candidates:
        a,b=[ids[f'{s.upper()}_{int(r[s]):04d}'] for s in ('a','b')]
        result='unverified' if {a,b}&{'?','*'} else 'correct' if a==b else 'wrong'
        totals[result]+=1
        r.update(id_A=a,id_B=b,result=result)
    totals.update(proposals=len(candidates),unrecovered=totals['verifiable_pairs']-totals['correct'])
    return totals,candidates

if __name__=='__main__':
    root=Path(sys.argv[1])
    if len(sys.argv)==2:
        prepare(root)
        print(root/'kontrola.html')
    else:
        totals,rows=evaluate(root,Path(sys.argv[2]))
        out=root/'audyt'
        out.mkdir()
        (out/'wynik.json').write_text(json.dumps(totals,indent=2)+'\n')
        with (out/'pary.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames='a b overlap distance_mm decision id_A id_B result'.split())
            w.writeheader()
            w.writerows(rows)
        print(totals)
