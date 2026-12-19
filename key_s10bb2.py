"""Provisional P5 physical seams and anonymized audit panels, never model predictions."""
import argparse,csv,hashlib,itertools,json,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from key_s10ax import relation,mask_gap,box
from evaluate_s10ax import strict
from transfer_s10ba import save,validate_key
VIEWS=('original','reconstructed')
def in_group(row,cal,margin=55):
    if not row.get('agreement'):return False
    a,b=[row[k][0] for k in VIEWS];group=cal[str(a['page'])]['groups'][0]
    bounds=np.array(group['bbox'])
    return all(np.all(np.array([q['x'],q['y']])>=bounds[0]-margin) and np.all(np.array([q['x'],q['y']])<=bounds[1]+margin) for q in (a,b))
def pair(a,b,ia,ib):
    if a['agreement']['group']!=b['agreement']['group']:return None
    aa,bb=[[x[v][0] for v in VIEWS] for x in (a,b)]
    vals=[relation(r,s,ia.size,ib.size) for r,s in zip(aa,bb)]
    if not all(x['dy']>0 and abs(x['gap'])<=20 and x['overlap']>=.60 for x in vals) or abs(vals[0]['dx']-vals[1]['dx'])>12:return None
    ia=ia.rotate(180) if aa[0]['turn'] else ia;ib=ib.rotate(180) if bb[0]['turn'] else ib
    gaps=[mask_gap(ia,ib,r,s) for r,s in zip(aa,bb)]
    r=dict(src=a['id'],dst=b['id'],src_turn=aa[0]['turn'],dst_turn=bb[0]['turn'],group=a['agreement']['group'],references=vals,mask_gap=gaps,dx=float(np.mean([x['dx'] for x in vals])),dy=float(np.mean([x['dy'] for x in vals])),review='uncertain')
    r['strict']=strict(r);return r
def panel(r,a,b,ia,ib,refdir,aligned,out):
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=lambda n:ImageFont.truetype(font,n)
    ia=ia.rotate(180) if r['src_turn'] else ia;ib=ib.rotate(180) if r['dst_turn'] else ib
    canvas=Image.new('RGB',(800,530),'white');d=ImageDraw.Draw(canvas);page=a['original'][0]['page']
    for k,v in enumerate(VIEWS):
        u,w=a[v][0],b[v][0];A,B=box(u,ia.size),box(w,ib.size)
        x0,y0=np.floor(np.minimum(A[:2],B[:2])-4).astype(int);x1,y1=np.ceil(np.maximum(A[2:],B[2:])+4).astype(int)
        z=min(175/(x1-x0),450/(y1-y0));size=(max(1,round((x1-x0)*z)),max(1,round((y1-y0)*z)))
        im=Image.new('RGBA',size,'#ededed')
        for pic,bb in ((ia,A),(ib,B)):
            im.alpha_composite(pic.resize((max(1,round((bb[2]-bb[0])*z)),max(1,round((bb[3]-bb[1])*z)))),(round((bb[0]-x0)*z),round((bb[1]-y0)*z)))
        ref=Image.open(refdir/f'page{page}-003.jpg' if k==0 else aligned/f'aligned_{page}.jpg').convert('RGB')
        x=400*k+8; canvas.paste(im.convert('RGB'),(x,50));canvas.paste(ref.crop((x0,y0,x1,y1)).resize(size),(x+190,50))
        d.text((x,8),'Ścinki',font=f(17),fill='black');d.text((x+190,8),'Oryginał' if k==0 else 'Rekonstrukcja',font=f(17),fill='black')
    canvas.save(out)
def build(files,folder,refdir,aligned,calfile,out):
    out.mkdir(exist_ok=True,parents=True);(out/'review').mkdir(exist_ok=True)
    rows=[r for p in files for r in json.loads(p.read_text())['rows']];assert len({r['id'] for r in rows})==len(rows)
    cal=json.loads(calfile.read_text());selected=[r for r in rows if in_group(r,cal)]
    byid={r['id']:r for r in selected};images={r['id']:Image.open(folder/'pieces'/f"{r['id']}.png").convert('RGBA') for r in selected}
    found=[]
    for a,b in itertools.permutations(selected,2):
        hit=pair(a,b,images[a['id']],images[b['id']])
        if hit:found.append(hit)
    key=sorted(found,key=lambda r:(r['src'],r['dst']))
    ids=[r['id'] for r in csv.DictReader((folder/'pieces.csv').open()) if not int(r['review'])];validate_key(key,ids)
    save(out/'key.json',key)
    order=list(range(len(key)));random.Random(51083).shuffle(order)
    mapping={}
    with (out/'review'/'ocena.csv').open('w') as f:
        writer=csv.writer(f);writer.writerow(['plansza','ocena confirmed/rejected/uncertain','uzasadnienie'])
        for i,j in enumerate(order,1):
            tag=f'P{i:03}';r=key[j];a,b=byid[r['src']],byid[r['dst']]
            panel(r,a,b,images[a['id']],images[b['id']],refdir,aligned,out/'review'/f'{tag}.png');writer.writerow([tag,'','']);mapping[tag]=j
    (out/'review_mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
    summary=dict(rows=len(rows),agreement=sum(bool(r['agreement']) for r in rows),registered=len(selected),excluded_group=sum(bool(r['agreement']) for r in rows)-len(selected),groups={g:sum(x['agreement']['group']==g for x in selected) for g in sorted({x['agreement']['group'] for x in selected})},candidate_pairs=len(key),strict=sum(r['strict'] for r in key),strict_groups=sorted({r['group'] for r in key if r['strict']}),confirmed=0)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('folder','refdir','aligned','calfile','out'):p.add_argument(k,type=Path)
    p.add_argument('files',type=Path,nargs='+');a=p.parse_args();build(a.files,a.folder,a.refdir,a.aligned,a.calfile,a.out)
