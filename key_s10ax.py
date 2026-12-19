"""Vertical provisional key from two frozen registration references, never model scores."""
import argparse,csv,json,hashlib,itertools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
PARAMS={'p2':('official','duke'),'p3':('original','reconstructed'),'p4':('original','reconstructed')}

def refs(r,ds):
    return [r[k] if ds=='p2' else r[k][0] for k in PARAMS[ds]]

def box(r,sz):
    w,h=sz;return np.array([r['x']-w*r['scale']/2,r['y']-h*r['scale']/2,r['x']+w*r['scale']/2,r['y']+h*r['scale']/2])

def relation(a,b,sa,sb):
    A,B=box(a,sa),box(b,sb);s=(a['scale']+b['scale'])/2
    overlap=(min(A[2],B[2])-max(A[0],B[0]))/min(A[2]-A[0],B[2]-B[0])
    return dict(gap=float((B[1]-A[3])/s),overlap=float(overlap),dx=float((B[0]-A[0])/s),dy=float((B[1]-A[1])/s))

def mask_gap(a,b,ra,rb):
    A,B=box(ra,a.size),box(rb,b.size);s=(ra['scale']+rb['scale'])/2
    lo=max(A[0],B[0]);hi=min(A[2],B[2]);x=np.arange(np.ceil(lo/s),np.floor(hi/s)+1)*s
    if not len(x):return None
    am=np.asarray(a)[...,3]>=128;bm=np.asarray(b)[...,3]>=128
    ia=np.clip(np.rint((x-A[0])/ra['scale']).astype(int),0,a.width-1);ib=np.clip(np.rint((x-B[0])/rb['scale']).astype(int),0,b.width-1)
    u=am[:,ia];v=bm[:,ib];ok=u.any(0)&v.any(0)
    if ok.sum()<.5*len(x):return None
    bottom=A[1]+(a.height-u[:,ok][::-1].argmax(0))*ra['scale'];top=B[1]+v[:,ok].argmax(0)*rb['scale']
    d=(top-bottom)/s;return dict(median=float(np.median(d)),q10=float(np.quantile(d,.1)),q90=float(np.quantile(d,.9)),n=int(ok.sum()))

def generate(folder,keydir,out,ds):
    raw=keydir/'registration.json';d=json.loads(raw.read_text());rows=d if isinstance(d,list) else d['rows'];rr=[x for x in rows if x.get('accepted') or x.get('agreement')]
    table={r['id']:r for r in csv.DictReader((folder/'pieces.csv').open())};rr=[r for r in rr if r['id'] in table and not int(table[r['id']]['review'])]
    ims={}
    for r in rr:
        f=folder/'pieces'/f"{r['id']}.png";assert hashlib.sha256(f.read_bytes()).hexdigest()==table[r['id']]['sha256'];ims[r['id']]=Image.open(f).convert('RGBA')
    out.mkdir(parents=True,exist_ok=True);p=out/'panels';p.mkdir(exist_ok=True)
    ref_paths={'p2':[], 'p3':[keydir/'p3-003.jpg',keydir/'p3-004.jpg'], 'p4':[keydir/'original_aligned.png']}[ds]
    ref_images=[Image.open(f).convert('RGB') for f in ref_paths if f.exists()]
    candidates=[]
    for a,b in itertools.permutations(rr,2):
        if ds!='p2' and a['agreement']['group']!=b['agreement']['group']:continue
        ia,ib=ims[a['id']],ims[b['id']];av,bv=refs(a,ds),refs(b,ds)
        if av[0]['turn']!=av[1]['turn'] or bv[0]['turn']!=bv[1]['turn']:continue
        vals=[relation(r,s,ia.size,ib.size) for r,s in zip(av,bv)]
        if min(x['dy'] for x in vals)<=0 or max(abs(x['gap']) for x in vals)>20 or min(x['overlap'] for x in vals)<.60 or abs(vals[0]['dx']-vals[1]['dx'])>12:continue
        ia=ia.rotate(180) if av[0]['turn'] else ia;ib=ib.rotate(180) if bv[0]['turn'] else ib
        mg=[mask_gap(ia,ib,r,s) for r,s in zip(av,bv)]
        candidates.append(dict(src=a['id'],dst=b['id'],src_turn=av[0]['turn'],dst_turn=bv[0]['turn'],references=vals,mask_gap=mg,dx=float(np.mean([x['dx'] for x in vals])),dy=float(np.mean([x['dy'] for x in vals]))))
    candidates.sort(key=lambda r:(r['src'],r['dst']))
    for i,r in enumerate(candidates,1):
        a,b=[next(q for q in rr if q['id']==r[k]) for k in ('src','dst')];av,bv=refs(a,ds),refs(b,ds)
        ia,ib=ims[r['src']],ims[r['dst']];ia=ia.rotate(180) if r['src_turn'] else ia;ib=ib.rotate(180) if r['dst_turn'] else ib
        c=Image.new('RGB',(640,440),'white');draw=ImageDraw.Draw(c);draw.text((4,4),f"{i:02} {r['src']} / {r['dst']}   dx={r['dx']:+.1f}",fill='black')
        for k,(u,v) in enumerate(zip(av,bv)):
            A,B=box(u,ia.size),box(v,ib.size);x0,y0=np.minimum(A[:2],B[:2])-3;x1,y1=np.maximum(A[2:],B[2:])+3;zoom=min(150/(x1-x0),370/(y1-y0))
            size=(max(1,round((x1-x0)*zoom)),max(1,round((y1-y0)*zoom)));im=Image.new('RGBA',size,'#ededed')
            for pic,bb in ((ia,A),(ib,B)):
                im.alpha_composite(pic.resize((max(1,round((bb[2]-bb[0])*zoom)),max(1,round((bb[3]-bb[1])*zoom)))),(round((bb[0]-x0)*zoom),round((bb[1]-y0)*zoom)))
            c.paste(im.convert('RGB'),(k*320,32));draw.text((k*320,18),PARAMS[ds][k]+' : fragmenty',fill='black')
            if k<len(ref_images):
                bounds=(int(x0),int(y0),int(np.ceil(x1)),int(np.ceil(y1)));crop=ref_images[k].crop(bounds).resize(size)
                c.paste(crop,(k*320+160,32));draw.text((k*320+160,18),'referencja',fill='black')
        c.save(p/f'{i:02}.png')
    (out/'provisional.json').write_text(json.dumps(candidates,indent=2)+'\n')
    (out/'source.json').write_text(json.dumps(dict(registration_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),registered=len(rr),candidate_count=len(candidates),reference_images=len(ref_images)),indent=2)+'\n')
    for start in range(0,len(candidates),6):
        n=min(6,len(candidates)-start);im=Image.new('RGB',(1280,440*((n+1)//2)), '#ddd')
        for j in range(n):im.paste(Image.open(p/f'{start+j+1:02}.png'),((j%2)*640,(j//2)*440))
        im.save(out/f'audit{start//6}.png')
    print(ds,len(rr),len(candidates))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('ds',choices=PARAMS)
    for k in ('folder','keydir','out'):p.add_argument(k,type=Path)
    a=p.parse_args();generate(a.folder,a.keydir,a.out,a.ds)
