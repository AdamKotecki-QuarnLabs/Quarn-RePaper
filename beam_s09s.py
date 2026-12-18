"""Known-key multi-step digital reconstruction. Shared pools, width-three beam."""
import argparse,csv,io,json,random,subprocess,zipfile,string
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from context_s09r import SOURCES, read_ocr, seam_cost
SEED=9032
WIDTH=3
OPTIONS=5
ARMS=['geometry','full','ocr']
LABELS=string.ascii_uppercase

def lines_of(im):
    stream=io.BytesIO();im.save(stream,format='PNG')
    txt=subprocess.run(['tesseract','stdin','stdout','tsv'],input=stream.getvalue(),capture_output=True,check=True).stdout.decode()
    lines=defaultdict(list)
    for r in csv.DictReader(io.StringIO(txt),delimiter='\t'):
        if r['text'].strip() and int(r['level'])==5:
            lines[tuple(r[k] for k in ('block_num','par_num','line_num'))].append(tuple(int(r[k]) for k in ('left','top','width','height')))
    h=int(np.median([w[3] for ws in lines.values() for w in ws]))
    H=int(1.9*h);W=5*h;rows=[];arr=np.asarray(im)
    for id,ws in lines.items():
        if len(ws)<4:continue
        y=int(np.median([w[1]+w[3] for w in ws]))-int(1.4*h)
        if y<0 or y+H>im.height:continue
        a=max(0,ws[0][0]);b=min(im.width,ws[-1][0]+ws[-1][2])
        if b-a>=4*W:rows.append((id,a,b,y))
    return arr,h,H,W,rows

def generate(pack,extra,out):
    out=Path(out);extra=Path(extra);rng=random.Random(SEED)
    (out/'pieces').mkdir(parents=True,exist_ok=True)
    key=[]
    with zipfile.ZipFile(pack) as z:
      for src in SOURCES:
        im=Image.open(io.BytesIO(z.read(src)) if src in z.namelist() else extra/src).convert('L')
        arr,h,H,W,rows=lines_of(im)
        pool=[];anchors=[]
        for line,lo,hi,y in rows:
            for x in range(lo,hi-W+1,max(1,h//4)):
                p=arr[y:y+H,x:x+W]
                if (p<140).mean()>=.025:pool.append((line,x,y,p.copy()))
            for x in range(lo,hi-4*W+1,max(1,h//5)):
                p=arr[y:y+H,x:x+4*W]
                if min((p[:,j*W:(j+1)*W]<140).mean() for j in range(4))<.025:continue
                kinds=[]
                for b in (W,2*W,3*W):
                    ink=p[:,b-1:b+1]<140
                    kinds.append('ink' if (ink[:,0]&ink[:,1]).sum()>0 else 'gap' if not ink.any() else 'edge')
                if 'ink' in kinds and 'gap' in kinds:anchors.append((line,x,y,p.copy(),kinds))
        rng.shuffle(anchors);used=set()
        print(src,'anchors',len(anchors),'pool',len(pool),flush=True)
        for _ in range(2):
            a=next(a for a in anchors if a[0] not in used);used.add(a[0])
            line,x,y,p,kinds=a;rid=len(key)+1;root=out/'pieces'/f'{rid:02d}';root.mkdir(exist_ok=True)
            Image.fromarray(p[:,:W]).save(root/'anchor.png')
            correct=[];stages=[]
            for j in (1,2,3):
                true=p[:,j*W:(j+1)*W];n=max(2,h//3);ref=true[:,:n]<140
                candidates=sorted((q for q in pool if q[0]!=line),key=lambda q:float(np.mean((q[3][:,:n]<140)!=ref)))
                neg=[];seen={line}
                for q in candidates:
                    if q[0] in seen or np.array_equal(q[3],true):continue
                    seen.add(q[0]);neg.append(q)
                    if len(neg)==4:break
                if len(neg)!=4:raise ValueError(src)
                opts=[(line,x+j*W,y,true)]+neg;rng.shuffle(opts)
                expected=None;entries=[]
                for k,(l,xx,yy,pix) in enumerate(opts):
                    id=f'S{j}{k+1}'
                    Image.fromarray(pix).save(root/f'{id}.png')
                    if l==line:expected=id
                    entries.append(dict(id=id,line=l,x=xx,y=yy))
                if expected is None:raise ValueError('no true')
                correct.append(expected);stages.append(entries)
            key.append(dict(root=rid,source=src,anchor=dict(line=line,x=x,y=y,W=W,H=H),correct=correct,kinds=kinds,stages=stages))
    (out/'key.json').write_text(json.dumps(key,indent=2))

def load_path(root,path):
    return [np.asarray(Image.open(root/f'{x}.png').convert('L')) for x in ['anchor']+path]

def expansions(beam,stage):
    return [p+[f'S{stage}{k+1}'] for p in beam for k in range(OPTIONS)]

def cost(root,path):
    arr=load_path(root,path)
    return sum(seam_cost(a,b) for a,b in zip(arr,arr[1:]))

def panel(path,root,options):
    ims=[np.concatenate(load_path(root,p),axis=1) for p in options]
    H,W=ims[0].shape;scale=min(1080/W,68/H)
    height=max(91,round(H*scale)+20);canvas=Image.new('RGB',(1200,height*len(ims)+8),'white')
    d=ImageDraw.Draw(canvas);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    parts=len(options[0])+1
    for i,arr in enumerate(ims):
        pic=Image.fromarray(arr).resize((round(W*scale),round(H*scale)),Image.Resampling.NEAREST)
        x=625-pic.width//2;y=i*height+10;canvas.paste(pic,(x,y))
        d.text((25,y+10),LABELS[i],font=font,fill='black')
        for j in range(1,parts):
            xx=x+round(pic.width*j/parts)
            d.line((xx,y-6,xx,y-1),fill='#2563eb',width=2)
            d.line((xx,y+pic.height+1,xx,y+pic.height+6),fill='#2563eb',width=2)
        d.rectangle((x-1,y-1,x+pic.width,y+pic.height),outline='#a0a0a0',width=1)
    canvas.save(path)

def judgments(path,n):
    raw=json.loads(path.read_text())
    d={int(r['root']):r for r in raw}
    if len(d)!=n or len(raw)!=n or set(d)!=set(range(1,n+1)):raise ValueError('missing roots')
    return d

def prepare(out,step):
    out=Path(out);key=json.loads((out/'key.json').read_text());count=len(key)
    for arm in ARMS:
      sub=out/f'{arm}{step}';sub.mkdir(exist_ok=True)
      oldmap=None;oldjud=None
      if step>1:
          oldmap=json.loads((out/f'{arm}{step-1}_map.json').read_text())
          oldjud=judgments(out/f'{arm}{step-1}_judgments.json',count)
      maps={};geo=[]
      for k in key:
        i=k['root'];root=out/'pieces'/f'{i:02d}'
        if step==1:beam=[[]]
        else:
            ranks=oldjud[i]['ranked'];old=oldmap[str(i)]
            if len(ranks)!=WIDTH or len(set(ranks))!=WIDTH or any(r not in old for r in ranks):raise ValueError((arm,step,i,ranks))
            beam=[old[r] for r in ranks]
        opts=expansions(beam,step)
        # Re-randomize labels independent of truth; each arm sees same number.
        random.Random(SEED+100*step+i).shuffle(opts)
        maps[str(i)]={LABELS[j]:p for j,p in enumerate(opts)}
        if arm=='full':panel(sub/f'{i:02d}.png',root,opts)
        elif arm=='ocr':
            entries={LABELS[j]:read_ocr(np.concatenate(load_path(root,p),axis=1)) for j,p in enumerate(opts)}
            (sub/f'{i:02d}.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2))
        else:
            rank=sorted(maps[str(i)],key=lambda l:(cost(root,maps[str(i)][l]),l))[:WIDTH]
            geo.append(dict(root=i,ranked=rank,accept='N',reason='sum binary seam mismatch'))
      (out/f'{arm}{step}_map.json').write_text(json.dumps(maps,indent=2))
      if arm=='geometry':(out/f'{arm}{step}_judgments.json').write_text(json.dumps(geo,indent=2))

def evaluate(out):
    out=Path(out);key=json.loads((out/'key.json').read_text());rows=[];metrics=[]
    for arm in ARMS:
      for step in (1,2,3):
        mp=json.loads((out/f'{arm}{step}_map.json').read_text())
        d=judgments(out/f'{arm}{step}_judgments.json',len(key))
        for k in key:
            i=k['root'];r=d[i];rank=r['ranked'];m=mp[str(i)]
            if len(rank)!=WIDTH or len(set(rank))!=WIDTH or any(l not in m for l in rank):raise ValueError(r)
            if r.get('accept','N') not in ['N',rank[0]]:raise ValueError(r)
            paths=[m[l] for l in rank];truth=k['correct'][:step]
            rows.append(dict(arm=arm,step=step,root=i,source=k['source'],retained=int(truth in paths),top1=int(paths[0]==truth),correct_edges=sum(a==b for a,b in zip(paths[0],truth)),accept=r.get('accept','N'),accepted_correct=int(r.get('accept','N')!='N' and paths[0]==truth),accepted_wrong=int(r.get('accept','N')!='N' and paths[0]!=truth),ranking='|'.join('/'.join(p) for p in paths),truth='/'.join(truth),reason=r.get('reason','')))
        rr=[r for r in rows if r['arm']==arm and r['step']==step]
        metrics.append(dict(arm=arm,step=step,roots=len(rr),retained=sum(r['retained'] for r in rr),top1=sum(r['top1'] for r in rr),correct_edges=sum(r['correct_edges'] for r in rr),accepted_correct=sum(r['accepted_correct'] for r in rr),accepted_wrong=sum(r['accepted_wrong'] for r in rr),candidates=len(rr)*(5 if step==1 else 15)))
    return rows,metrics
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['generate','prepare','eval']);p.add_argument('out');p.add_argument('--pack');p.add_argument('--extra');p.add_argument('--step',type=int);p.add_argument('--docs');a=p.parse_args()
    if a.action=='generate':generate(a.pack,a.extra,a.out)
    elif a.action=='prepare':prepare(a.out,a.step)
    else:
        rows,metrics=evaluate(a.out)
        for name,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
            with (Path(a.docs)/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
        print(json.dumps(metrics,indent=2))
