"""Frozen new-text digital baskets. Isolate proposal recall from judge decisions."""
import argparse,csv,hashlib,io,json,random,re,subprocess,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from basket_s09t import panel
SEED=9035
ARMS=['edge','wide','lines','ocr']
N=24
FONTDIR=Path('/usr/share/fonts/truetype/liberation')

def render(text,fontname):
    f=ImageFont.truetype(str(FONTDIR/fontname),32);words=text.split();lines=[];line=''
    for w in words:
        s=(line+' '+w).strip()
        if f.getlength(s)>1080:lines.append(line);line=w
        else:line=s
    if line:lines.append(line)
    im=Image.new('L',(1120,48*len(lines)+20),255);d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):d.text((20,10+48*i),l,font=f,fill=0)
    return np.asarray(im),lines

def generate(pack,out):
    out=Path(out);rng=random.Random(SEED);keys=[]
    missing_ids=rng.sample(range(1,N+1),12);positions=[1]*4+[2]*4+[3]*4;rng.shuffle(positions);missing=dict(zip(missing_ids,positions))
    with zipfile.ZipFile(pack) as z:
        names=sorted(n for n in z.namelist() if '/my_dataset/' in n and n.endswith('.md'))[:8]
        for j,name in enumerate(names):
            # Ignore document metadata, re-render body in three font families.
            txt=z.read(name).decode().splitlines();txt=' '.join(s for s in txt if s and not s.startswith(('#','**Date:')))
            arr,lines=render(txt,['LiberationSerif-Regular.ttf','LiberationSans-Regular.ttf','LiberationMono-Regular.ttf'][j%3])
            H,W=96,148
            page=out/'pages'/f'{j+1:02d}.png';page.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(arr).save(page)
            bands=[];pool=[];anchors=[]
            for row in range(len(lines)-1):
                y=10+48*row;band=arr[y:y+H]; 
                if band.shape[0]!=H:continue
                for x in range(20,arr.shape[1]-W,12):
                    p=band[:,x:x+W]
                    if (p<140).mean()>=.035:pool.append((row,x,p.copy()))
                for x in range(20,arr.shape[1]-4*W,9):
                    p=band[:,x:x+4*W];parts=[p[:,k*W:(k+1)*W] for k in range(4)]
                    if min((q<140).mean() for q in parts)<.035:continue
                    kinds=['ink' if ((a[:,-1]<140)&(b[:,0]<140)).any() else 'gap' if not ((a[:,-1]<140)|(b[:,0]<140)).any() else 'edge' for a,b in zip(parts,parts[1:])]
                    if 'ink' in kinds:anchors.append((row,x,parts,kinds))
            rng.shuffle(anchors);used=set()
            for _ in range(3):
                row,x,parts,kinds=next(a for a in anchors if a[0] not in used);used.add(row)
                rid=len(keys)+1;omit=missing.get(rid);items=[];seen={parts[0].tobytes()};root=out/'pieces'/f'{rid:02d}';root.mkdir(parents=True,exist_ok=True);Image.fromarray(parts[0]).save(root/'anchor.png')
                for k in (1,2,3):
                    t=parts[k]
                    if k!=omit:items.append((k,row,x+k*W,t));seen.add(t.tobytes())
                    neg=sorted((p for p in pool if abs(p[0]-row)>=2),key=lambda p:float(np.mean((p[2][:,:5]<140)!=(t[:,:5]<140))))
                    rows=set();n=0;limit=(6 if k<3 else 5)+int(k==omit)
                    for ry,xx,p in neg:
                        if ry in rows or p.tobytes() in seen or np.array_equal(p,t):continue
                        items.append((None,ry,xx,p));rows.add(ry);seen.add(p.tobytes());n+=1
                        if n==limit:break
                    if n!=limit:raise ValueError((name,row,n))
                if len(items)!=20:raise ValueError(len(items))
                rng.shuffle(items);truth=['ABSENT']*3;meta=[]
                for idx,(k,ry,xx,p) in enumerate(items,1):
                    pid=f'P{idx:02d}';Image.fromarray(p).save(root/f'{pid}.png')
                    if k:truth[k-1]=pid
                    meta.append(dict(id=pid,row=ry,x=xx))
                keys.append(dict(root=rid,source=Path(name).name,anchor_row=row,anchor_x=x,truth=truth,missing=bool(omit),omitted_position=omit,kinds=kinds,pieces=meta))
    (out/'key.json').write_text(json.dumps(keys,indent=2))

def features(a,b):
    a=1-a.astype(float)/255;b=1-b.astype(float)/255
    edge=float(np.mean((a[:,-1]>.45)!=(b[:,0]>.45)))
    # Penalize discontinuity relative to adjacent within-fragment columns; robust to sloped strokes.
    v=np.abs(a[:,-1]-b[:,0]);left=np.abs(a[:,-1]-a[:,-2]);right=np.abs(b[:,0]-b[:,1])
    smooth=float(np.mean(np.maximum(0,v-(left+right)/2)))
    # Compare vertically smoothed local occupancy, not the whole characters as exact mirrors.
    p=a[:,-5:].mean(axis=1);q=b[:,:5].mean(axis=1);window=np.ones(5)/5
    local=float(np.mean(np.abs(np.convolve(p,window,'same')-np.convolve(q,window,'same'))))
    wide=.50*edge+.30*smooth+.20*local
    lines=float(np.mean(np.abs(np.convolve(a.mean(axis=1),np.ones(7)/7,'same')-np.convolve(b.mean(axis=1),np.ones(7)/7,'same'))))
    return edge,wide,.65*wide+.35*lines

def ocr_conf(pair):
    im=Image.fromarray(pair);buf=io.BytesIO();im.save(buf,format='PNG')
    r=subprocess.run(['tesseract','stdin','stdout','--psm','6','tsv'],input=buf.getvalue(),capture_output=True,check=True,env={**__import__('os').environ,'OMP_THREAD_LIMIT':'1'})
    # Length-weighted confidence: not a language-model likelihood.
    conf=[(max(0,float(x['conf'])),len(x['text'])) for x in csv.DictReader(io.StringIO(r.stdout.decode()),delimiter='\t') if x['text'].strip() and x['level']=='5']
    return sum(c*n for c,n in conf)/max(1,sum(n for _,n in conf))/100

def load(root):return {p.stem:np.asarray(Image.open(p).convert('L')) for p in sorted(root.glob('*.png'))}
def allocate(parents,candidates,cost,arm):
    ranked=[sorted((x for x in candidates if x not in p),key=lambda x:(cost[p[-1] if p else 'anchor',x][arm],x)) for p in parents]
    if len(parents)==1:return [parents[0]+[x] for x in ranked[0][:12]]
    result=[p+[ls[0]] for p,ls in zip(parents,ranked)];options=[]
    for j,(p,ls) in enumerate(zip(parents,ranked)):
        for i,x in enumerate(ls[1:],1):options.append((cost[p[-1],x][arm]+.015*j,i,j,x))
    for _,_,j,x in sorted(options)[:12-len(parents)]:result.append(parents[j]+[x])
    return result

def run(out,docs):
    out=Path(out);docs=Path(docs);keys=json.loads((out/'key.json').read_text());rr=[];bb=[];details=[];blind={}
    for k in keys:
        rid=k['root'];root=out/'pieces'/f'{rid:02d}';imgs=load(root);ids=sorted(set(imgs)-{'anchor'});cost={}
        for a in imgs:
            for b in ids:
                if a!=b:cost[a,b]=features(imgs[a],imgs[b])
        # Only first-step OCR; separate from end-to-end loop and same candidate pool.
        with ThreadPoolExecutor(max_workers=8) as ex:ocr=list(ex.map(ocr_conf,(np.concatenate([imgs['anchor'],imgs[b]],axis=1) for b in ids)))
        for b,c in zip(ids,ocr):cost['anchor',b]=(*cost['anchor',b],.70*cost['anchor',b][2]+.30*(1-c))
        for step in (1,2,3):
            prefix=k['truth'][:step-1];t=k['truth'][step-1]
            if 'ABSENT' in prefix:continue
            last=prefix[-1] if prefix else 'anchor';arms=ARMS if step==1 else ARMS[:3]
            for arm in arms:
                ai=ARMS.index(arm);ordered=sorted((x for x in ids if x not in prefix),key=lambda x:(cost[last,x][ai],x))
                rank=ordered.index(t)+1 if t!='ABSENT' else None
                rr.append(dict(root=rid,source=k['source'],step=step,arm=arm,present=int(t!='ABSENT'),rank=rank or '',top3=int(rank is not None and rank<=3),top12=int(rank is not None and rank<=12)))
                for i,x in enumerate(ordered,1):details.append(dict(root=rid,step=step,arm=arm,id=x,rank=i,cost=round(cost[last,x][ai],8)))
        # autonomous geometric beam. No oracle in generation or pruning; evaluate only after.
        for ai,arm in enumerate(ARMS[:3]):
            parents=[[]]
            for step in (1,2,3):
                opts=allocate(parents,ids,cost,ai)
                def total(p):return sum(cost[a,b][ai] for a,b in zip(['anchor']+p[:-1],p))
                parents=sorted(opts,key=lambda p:(total(p),p))[:3]
                truth=k['truth'][:step];bb.append(dict(root=rid,source=k['source'],missing=int(k['missing']),step=step,arm=arm,available=int('ABSENT' not in truth),offered=int(truth in opts),top3=int(truth in parents),top1=int(truth==parents[0])))
        # Save identical-format blind panels for all four first-step arms for later Terra run.
        for ai,arm in enumerate(ARMS):
            opts=allocate([[]],ids,cost,ai);random.Random(SEED+rid*10+ai).shuffle(opts)
            dr=out/'blind'/arm;dr.mkdir(parents=True,exist_ok=True);panel(dr/f'{rid:02d}.png',root,opts)
            blind.setdefault(arm,{})[str(rid)]={chr(65+i):p for i,p in enumerate(opts)}
        print('root',rid,flush=True)
    (out/'blind_map.json').write_text(json.dumps(blind,indent=2))
    for fn,rows in [('oracle.csv',rr),('beam.csv',bb),('rankings.csv',details)]:
        with (docs/fn).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['generate','run']);p.add_argument('out');p.add_argument('--pack');p.add_argument('--docs');a=p.parse_args()
    if a.action=='generate':generate(a.pack,a.out)
    else:run(a.out,a.docs)
