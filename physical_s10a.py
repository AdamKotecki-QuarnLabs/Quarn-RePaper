"""Controlled physical grid pilot. Keep the custody CSV outside solver workspaces."""
import argparse, csv, json, random, secrets
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
from scipy.ndimage import label, find_objects
FIELDS = ['group','sheet','row','col','id','present','tray','slot','rotation']
DIRECTIONS = {'RIGHT':(0,1),'DOWN':(1,0),'LEFT':(0,-1),'UP':(-1,0)}
OPPOSITE = {'RIGHT':'LEFT','LEFT':'RIGHT','UP':'DOWN','DOWN':'UP'}
PRED = ['group','from_id','direction','to_id','rank','accepted']
def write_csv(path, fields, rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def read_csv(path):
    with open(path,newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def plan(out, rng=None):
    rng = rng or random.SystemRandom()
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for group,sheets in [('A',['A']),('B',['B']),('C',['C','D'])]:
        active=[]
        for sheet in sheets:
            missing=set() if sheet=='A' else set(rng.sample(range(36),4))
            for i in range(36):
                item=dict(group=group,sheet=sheet,row=i//6+1,col=i%6+1,id=secrets.token_hex(8),
                          present=int(i not in missing),tray='',slot='',rotation='')
                rows.append(item)
                if item['present']: active.append(item)
        rng.shuffle(active)
        for i,item in enumerate(active):
            item.update(tray=f'{group}{i//12+1:02}',slot=i%12+1, rotation=rng.choice([0,180]))
    write_csv(out/'PRIVATE_key.csv',FIELDS,rows)
    write_csv(out/'predictions_template.csv',PRED,[])
    return rows
def load_key(path):
    rows=read_csv(path)
    if len(rows)!=144 or len({r['id'] for r in rows})!=144: raise ValueError('invalid key IDs/count')
    expected={(g,s,r,c) for g,s in [('A','A'),('B','B'),('C','C'),('C','D')] for r in range(1,7) for c in range(1,7)}
    actual={(x['group'],x['sheet'],int(x['row']),int(x['col'])) for x in rows}
    if expected!=actual: raise ValueError('invalid coordinates')
    for s,n in [('A',36),('B',32),('C',32),('D',32)]:
        if sum(x['present']=='1' for x in rows if x['sheet']==s)!=n: raise ValueError('wrong presence count')
    seen=set()
    for x in rows:
        if x['present'] not in ('0','1'): raise ValueError('presence')
        if x['present']=='1':
            k=x['tray'],int(x['slot'])
            if k in seen or not 1<=k[1]<=12 or x['rotation'] not in ('0','180') or not k[0].startswith(x['group']): raise ValueError('tray assignment')
            seen.add(k)
        elif any(x[k] for k in ('tray','slot','rotation')): raise ValueError('absent assigned')
    return rows
def slot_box(slot,dpi):
    # 3 columns × 4 rows on A4, centers (40,105,170) × (40,112,184,256) mm.
    x=40+65*((slot-1)%3); y=40+72*((slot-1)//3)
    return tuple(round(v*dpi/25.4) for v in (x-28,y-32,x+28,y+32))
def prepare(key,scans,out,dpi=600,groups='ABC'):
    rows=load_key(key); out=Path(out); scans=Path(scans)
    if out.exists(): raise ValueError('output must be new')
    if not groups or set(groups)-set('ABC'): raise ValueError('groups')
    trays=defaultdict(dict)
    for r in rows:
        if r['present']=='1' and r['group'] in groups: trays[r['tray']][int(r['slot'])]=r
    out.mkdir(parents=True); inventory=[]
    try:
        for tray,slots in sorted(trays.items()):
            im=Image.open(scans/f'{tray}.png').convert('RGB')
            w,h=im.size
            if abs(w-210*dpi/25.4)>0.015*w or abs(h-297*dpi/25.4)>0.015*h: raise ValueError(f'{tray}: expected full A4 at declared dpi')
            for slot in range(1,13):
                crop=im.crop(slot_box(slot,dpi))
                a=np.asarray(crop)
                # Fill enclosed dark text holes for a connected foreground outline.
                from scipy.ndimage import binary_fill_holes
                cc,n=label(binary_fill_holes(a.mean(axis=2)>110))
                counts=np.bincount(cc.ravel()); counts[0]=0
                best=int(counts.argmax()) if n else 0
                area=counts[best] if n else 0
                if slot not in slots:
                    if area>0.15*(30*40)*(dpi/25.4)**2: raise ValueError(f'{tray}/{slot}: unexpected piece')
                    continue
                if not n: raise ValueError(f'{tray}/{slot}: missing piece')
                large=sum(counts[1:]>0.15*(30*40)*(dpi/25.4)**2)
                if large!=1: raise ValueError(f'{tray}/{slot}: multiple or insufficient components')
                yy,xx=find_objects(cc,max_label=n)[best-1]
                width=(xx.stop-xx.start)*25.4/dpi; height=(yy.stop-yy.start)*25.4/dpi
                if xx.start==0 or yy.start==0 or xx.stop==crop.width or yy.stop==crop.height or not(24<=width<=36 and 32<=height<=48): raise ValueError(f'{tray}/{slot}: clipped or wrong dimensions {width:.1f}×{height:.1f} mm')
                mask=(cc[yy,xx]==best)
                rgb=a[yy,xx].copy(); rgb[~mask]=255
                ident=slots[slot]['id']; name=f'{ident}.png'; mname=f'{ident}_mask.png'
                Image.fromarray(rgb).save(out/name)
                Image.fromarray(mask.astype('uint8')*255).save(out/mname)
                inventory.append(dict(group=slots[slot]['group'],id=ident,image=name,mask=mname))
        write_csv(out/'inventory.csv',['group','id','image','mask'],sorted(inventory,key=lambda x:x['id']))
    except Exception:
        import shutil
        shutil.rmtree(out)
        raise
    return len(inventory)
def score(key,predictions,groups='ABC'):
    present=[r for r in load_key(key) if r['present']=='1' and r['group'] in groups]
    if not groups or set(groups)-set('ABC'): raise ValueError('groups')
    by_id={r['id']:r for r in present}
    at={(r['sheet'],int(r['row']),int(r['col'])):r['id'] for r in present}
    truth={}
    for r in present:
        for d,(dy,dx) in DIRECTIONS.items():
            neighbor=at.get((r['sheet'],int(r['row'])+dy,int(r['col'])+dx))
            if neighbor: truth[(r['id'],d)]=neighbor
    proposed=defaultdict(dict); accepted={}; implicit={}
    for r in read_csv(predictions):
        a,b,d=r['from_id'],r['to_id'],r['direction']; rank=int(r['rank'])
        if a==b or a not in by_id or b not in by_id or d not in DIRECTIONS or not 1<=rank<=12 or r['accepted'] not in ('0','1') or any(by_id[i]['group']!=r['group'] for i in (a,b)): raise ValueError('invalid prediction')
        k=a,d
        if rank in proposed[k] or b in proposed[k].values(): raise ValueError('duplicate candidate')
        proposed[k][rank]=b
        if r['accepted']=='1':
            for q,v in [(k,b),((b,OPPOSITE[d]),a)]:
                if q in implicit and implicit[q]!=v: raise ValueError('conflicting accepted neighbors')
                implicit[q]=v
            if k in accepted: raise ValueError('multiple accepted')
            accepted[k]=b
    def metrics(ids):
        t={k:v for k,v in truth.items() if k[0] in ids}
        p={k:v for k,v in proposed.items() if k[0] in ids}
        a={k:v for k,v in implicit.items() if k[0] in ids}
        correct=sum(t.get(k)==v for k,v in a.items())
        missing=0; outer=0
        for (i,d),v in a.items():
            if (i,d) in t: continue
            r=by_id[i]; dy,dx=DIRECTIONS[d]
            if 1<=int(r['row'])+dy<=6 and 1<=int(r['col'])+dx<=6: missing+=1
            else: outer+=1
        return dict(pieces=len(ids),true_directed=len(t),top1=sum(p.get(k,{}).get(1)==v for k,v in t.items()),
                    top3=sum(v in [b for rank,b in p.get(k,{}).items() if rank<=3] for k,v in t.items()),
                    top12=sum(v in p.get(k,{}).values() for k,v in t.items()),accepted_directed=len(a),
                    correct=correct,false_accepted=len(a)-correct,false_missing=missing,false_outer=outer,
                    precision=correct/len(a) if a else None,recall=correct/len(t) if t else None)
    return {'overall':metrics(set(by_id)),**{g:metrics({i for i,r in by_id.items() if r['group']==g}) for g in groups}}
if __name__=='__main__':
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('plan'); a.add_argument('out')
    b=sub.add_parser('prepare'); b.add_argument('key'); b.add_argument('scans'); b.add_argument('out'); b.add_argument('--dpi',type=int,default=600); b.add_argument('--groups',default='ABC')
    c=sub.add_parser('score'); c.add_argument('key'); c.add_argument('predictions'); c.add_argument('--groups',default='ABC')
    x=p.parse_args()
    if x.cmd=='plan': plan(x.out)
    elif x.cmd=='prepare': print(prepare(x.key,x.scans,x.out,x.dpi,x.groups))
    else: print(json.dumps(score(x.key,x.predictions,x.groups),indent=2))
