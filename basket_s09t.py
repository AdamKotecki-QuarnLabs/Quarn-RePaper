"""Common shuffled basket, equal proposal budgets, archived-prefix rescue."""
import argparse,csv,json,random,string,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from context_s09r import seam_cost
SEED=9033
LABELS=string.ascii_uppercase

def generate(previous,out):
    previous=Path(previous);out=Path(out);rng=random.Random(SEED)
    keys=json.loads((previous/'key.json').read_text());result=[]
    # One missing case per source, randomly selected within each pair.
    missing={rng.choice([i,i+1]) for i in (1,3,5,7)}
    for k in keys:
        i=k['root'];src=previous/'pieces'/f'{i:02d}';dest=out/'pieces'/f'{i:02d}';dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src/'anchor.png',dest/'anchor.png')
        allids=[p.stem for p in sorted(src.glob('S*.png'))];truth=k['correct'];omit=rng.choice(truth) if i in missing else None
        if omit:allids.remove(omit)
        records=[(s,src/f'{s}.png') for s in allids]
        if omit:
            # Add an unrelated negative from the other root of the same source.
            j=i+1 if i%2 else i-1;other=previous/'pieces'/f'{j:02d}'
            otherkey=next(k for k in keys if k['root']==j)
            negatives=[p for p in sorted(other.glob('S*.png')) if p.stem not in otherkey['correct']]
            # Avoid duplicated visible pieces.
            occupied={p.read_bytes() for _,p in records}
            p=next(p for p in negatives if p.read_bytes() not in occupied)
            records.append(('replacement',p))
        rng.shuffle(records);mapping={}
        for j,(s,p) in enumerate(records):
            label=f'P{j+1:02d}';shutil.copyfile(p,dest/f'{label}.png');mapping[s]=label
        result.append(dict(root=i,source=k['source'],truth=[mapping.get(s,'ABSENT') for s in truth],missing=bool(omit),omitted_position=truth.index(omit)+1 if omit else None))
    (out/'key.json').write_text(json.dumps(result,indent=2))

def load(root,p):
    return [np.asarray(Image.open(root/f'{x}.png').convert('L')) for x in ['anchor']+p]

def choices(root,parent):
    candidates=[p.stem for p in root.glob('P*.png') if p.stem not in parent]
    last=load(root,parent)[-1]
    return sorted(candidates,key=lambda x:(seam_cost(last,np.asarray(Image.open(root/f'{x}.png').convert('L'))),x))

def expand(root,parents,per,offset=0):
    return [p+[i] for p in parents for i in choices(root,p)[offset:offset+per]]

def panel(path,root,options):
    ims=[np.concatenate(load(root,p),axis=1) for p in options]
    H,W=ims[0].shape;scale=min(1080/W,68/H);height=max(91,round(H*scale)+20)
    canvas=Image.new('RGB',(1200,height*len(ims)+8),'white');d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    parts=len(options[0])+1
    for i,arr in enumerate(ims):
        pic=Image.fromarray(arr).resize((round(W*scale),round(H*scale)),Image.Resampling.NEAREST)
        x=625-pic.width//2;y=i*height+10;canvas.paste(pic,(x,y));d.text((25,y+10),LABELS[i],font=font,fill='black')
        for j in range(1,parts):
            xx=x+round(pic.width*j/parts)
            d.line((xx,y-6,xx,y-1),fill='#2563eb',width=2);d.line((xx,y+pic.height+1,xx,y+pic.height+6),fill='#2563eb',width=2)
        d.rectangle((x-1,y-1,x+pic.width,y+pic.height),outline='#a0a0a0',width=1)
    canvas.save(path)

def read(out,arm,n=8):
    raw=json.loads((out/f'{arm}_judgments.json').read_text())
    mp=json.loads((out/f'{arm}_map.json').read_text());d={int(r['root']):r for r in raw}
    if set(d)!=set(range(1,n+1)) or len(raw)!=n:raise ValueError(arm)
    result={}
    for i,r in d.items():
        rank=r['ranked'];m=mp[str(i)]
        if len(rank)!=6 or len(set(rank))!=6 or any(x not in m for x in rank):raise ValueError(r)
        if r['accept'] not in ['NONE',rank[0]]:raise ValueError(r)
        result[i]=([m[x] for x in rank],r)
    return result

def prepare(out,arm):
    out=Path(out);keys=json.loads((out/'key.json').read_text())
    sub=out/arm;sub.mkdir(exist_ok=True);mp={}
    if arm!='start':
        prev=read(out,'start' if arm.endswith('2') else arm[0]+'2' if arm.endswith('3') else 'b2')
    if arm in ['rescue','control']:final=read(out,'b3')
    for k in keys:
        i=k['root'];root=out/'pieces'/f'{i:02d}'
        if arm=='start':opts=expand(root,[[]],15)
        elif arm in ['g2','g3']:opts=expand(root,prev[i][0][:1],12)
        elif arm in ['b2','b3']:opts=expand(root,prev[i][0][:3],4)
        elif arm=='rescue':opts=final[i][0][:3]+expand(root,prev[i][0][3:6],4)
        elif arm=='control':opts=final[i][0][:3]+expand(root,prev[i][0][:3],4,offset=4)
        else:raise ValueError(arm)
        if len(opts)!=(15 if arm in ['start','rescue','control'] else 12) or len({tuple(p) for p in opts})!=len(opts):raise ValueError((arm,i))
        random.Random(SEED+100*['start','g2','b2','g3','b3','rescue','control'].index(arm)+i).shuffle(opts)
        mp[str(i)]={LABELS[j]:p for j,p in enumerate(opts)}
        panel(sub/f'{i:02d}.png',root,opts)
    (out/f'{arm}_map.json').write_text(json.dumps(mp,indent=2))

def evaluate(out,docs):
    out=Path(out);docs=Path(docs);keys=json.loads((out/'key.json').read_text());rows=[];metrics=[]
    for arm in ['start','g2','b2','g3','b3','rescue','control']:
        result=read(out,arm);step=1 if arm=='start' else 2 if arm.endswith('2') else 3
        for k in keys:
            i=k['root'];paths,r=result[i];truth=k['truth'][:step];present='ABSENT' not in truth
            # At start, width 1 and 3 measured from same ranking. Later g uses only first.
            width=1 if arm.startswith('g') else 3
            top1=paths[0]==truth;retained=truth in paths[:width]
            rows.append(dict(arm=arm,root=i,step=step,source=k['source'],missing=int(k['missing']),prefix_available=int(present),
                top1=int(top1),retained=int(retained),top3=int(truth in paths[:3]),accept=r['accept'],correct_accept=int(top1 and r['accept']!='NONE'),
                wrong_accept=int(not top1 and r['accept']!='NONE'),abstain=int(r['accept']=='NONE'),ranking='|'.join('/'.join(p) for p in paths),truth='/'.join(truth),reason=r['reason']))
        for subset in ['all','complete','missing']:
            rr=[r for r in rows if r['arm']==arm and (subset=='all' or bool(r['missing'])==(subset=='missing'))]
            metrics.append(dict(arm=arm,subset=subset,roots=len(rr),prefix_available=sum(r['prefix_available'] for r in rr),top1=sum(r['top1'] for r in rr),
                retained=sum(r['retained'] for r in rr),top3=sum(r['top3'] for r in rr),correct_accept=sum(r['correct_accept'] for r in rr),
                wrong_accept=sum(r['wrong_accept'] for r in rr),abstain=sum(r['abstain'] for r in rr)))
    for fn,data in [('decisions.csv',rows),('metrics.csv',metrics)]:
        with (docs/fn).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    for m in metrics:print(m)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['generate','prepare','eval']);p.add_argument('out');p.add_argument('--previous');p.add_argument('--arm');p.add_argument('--docs');a=p.parse_args()
    if a.action=='generate':generate(a.previous,a.out)
    elif a.action=='prepare':prepare(a.out,a.arm)
    else:evaluate(a.out,a.docs)
