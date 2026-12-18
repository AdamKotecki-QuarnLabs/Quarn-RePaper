"""Blind independent final-chain audit; compare full views and local seam magnification."""
import argparse,csv,json,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from judge_s09x import get_map as mx,read_judgments as rx
from judge_s09w import get_map as mw,read_judgments as rw
SEED=9038
MODES=['full','zoom'];N=42
LABELS='ABC'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def draw_panel(path,root,opts,zoom=False):
    a=[np.concatenate([np.asarray(Image.open(root/f'{x}.png').convert('L')) for x in ['anchor']+p],axis=1) for p in opts]
    h,w=a[0].shape;fw=w//4;scale=1.65;picw=round(w*scale);pich=round(h*scale);rh=414 if zoom else 207
    canvas=Image.new('RGB',(1100,rh*3+12),'white');d=ImageDraw.Draw(canvas);f=ImageFont.truetype(FONT,24);small=ImageFont.truetype(FONT,17)
    for i,arr in enumerate(a):
        y=i*rh+18;x=(1100-picw)//2+20
        d.text((12,y+52),LABELS[i],font=f,fill='black')
        pic=Image.fromarray(arr).resize((picw,pich),Image.Resampling.NEAREST);canvas.paste(pic,(x,y+12))
        for j in (1,2,3):
            xx=x+round(j*fw*scale);d.line((xx,y+4,xx,y+11),fill='#2563eb',width=3);d.line((xx,y+pich+13,xx,y+pich+20),fill='#2563eb',width=3);d.text((xx-5,y-15),str(j),font=small,fill='#2563eb')
        if zoom:
            for j in (1,2,3):
                crop=Image.fromarray(arr[:,j*fw-60:j*fw+60]).resize((240,h*2),Image.Resampling.NEAREST)
                cx=110+j*280-280;cy=y+pich+45;canvas.paste(crop,(cx,cy))
                d.rectangle((cx-1,cy-1,cx+240,cy+h*2),outline='#a0a0a0');d.line((cx+120,cy-4,cx+120,cy+1),fill='#2563eb',width=3);d.line((cx+120,cy+h*2,cx+120,cy+h*2+5),fill='#2563eb',width=3);d.text((cx-25,cy+3),str(j),font=small,fill='#2563eb')
        if i<2:d.line((10,(i+1)*rh,1090,(i+1)*rh),fill='#cbd5e1',width=2)
    canvas.save(path)

def prepare(x,v,w,out):
    x=Path(x);v=Path(v);w=Path(w);out=Path(out)
    # From S09x all strong final candidates, then S09w all edge final candidates.
    sets=[('S09x',x,x,rx(x,'strong',3,mx(x,'strong',3))),('S09w',v,w,rw(w,'edge',3,mw(v,w,'edge',3)))]
    records=[]
    for cohort,source,_,results in sets:
        for i,(parents,r) in sorted(results.items(),key=lambda z:int(z[0])):
            k=len(records)+1;opts=parents.copy();random.Random(SEED+k).shuffle(opts);mp=dict(zip(LABELS,opts));top=next(a for a,p in mp.items() if p==parents[0])
            for mode in MODES:
                d=out/mode;d.mkdir(parents=True,exist_ok=True);draw_panel(d/f'{k:02d}.png',source/'pieces'/f'{int(i):02d}',opts,mode=='zoom')
            records.append(dict(id=k,cohort=cohort,root=int(i),options=mp,prior_top=top,prior_accept=int(r['accept']!='NONE')))
    if len(records)!=N:raise ValueError(len(records))
    (out/'map.json').write_text(json.dumps(records,indent=2))

def validate(r):
    if set(r['seams'])!=set(LABELS) or any(len(v)!=3 or any(s not in ['PASS','FAIL','UNCLEAR'] for s in v) for v in r['seams'].values()):raise ValueError(r)
    passed=[a for a,v in r['seams'].items() if v==['PASS']*3]
    if r['choice'] not in ['NONE']+passed or (r['choice']!='NONE' and len(passed)!=1):raise ValueError(r)
    return r['choice']
def read_audit(out,mode):
    result={}
    for grp in (1,2,3):
        data=json.loads((out/f'{mode}_{grp}.json').read_text())
        if sorted(r['id'] for r in data)!=list(range((grp-1)*14+1,grp*14+1)):raise ValueError((mode,grp))
        for r in data:validate(r);result[r['id']]=r
    return result

def evaluate(x,v,out,docs):
    out=Path(out);docs=Path(docs);keys={co:{r['root']:r for r in json.loads((Path(p)/'key.json').read_text())} for co,p in [('S09x',x),('S09w',v)]}
    records=json.loads((out/'map.json').read_text());audits={m:read_audit(out,m) for m in MODES};rows=[];details=[]
    for r in records:
        i=r['id'];k=keys[r['cohort']][r['root']];truth=k['truth'];correct=[a for a,p in r['options'].items() if p==truth];actual=correct[0] if correct else 'ABSENT'
        base=r['prior_top'] if r['prior_accept'] else 'NONE';choices={m:audits[m][i]['choice'] for m in MODES}
        policies={'baseline':base,**{f'gate_{m}':base if choices[m]==base else 'NONE' for m in MODES},'gate_both':base if all(choices[m]==base for m in MODES) else 'NONE',**{f'audit_{m}':choices[m] for m in MODES}}
        for policy,choice in policies.items():
            rows.append(dict(id=i,cohort=r['cohort'],root=r['root'],missing=int(k['missing']),available=int(actual!='ABSENT'),policy=policy,choice=choice,correct=int(choice!='NONE' and choice==actual),wrong=int(choice!='NONE' and choice!=actual),abstain=int(choice=='NONE'),prior_correct=int(base==actual and base!='NONE'),prior_wrong=int(base not in ['NONE',actual]),truth=actual))
        for mode,a in audits.items():
            for opt,grades in a[i]['seams'].items():
                p=['anchor']+r['options'][opt];meta={m['id']:(m['row'],m['x']) for m in k['pieces']};meta['anchor']=(k['anchor_row'],k['anchor_x'])
                good=[int(meta[b][0]==meta[c][0] and meta[c][1]-meta[b][1]==148) for b,c in zip(p,p[1:])]
                for j,(grade,g) in enumerate(zip(grades,good),1):details.append(dict(id=i,cohort=r['cohort'],root=r['root'],mode=mode,option=opt,seam=j,grade=grade,true_adjacent=g,choice=a[i]['choice'],reason=a[i]['reason']))
    metrics=[]
    for co in ['all','S09x','S09w']:
        for policy in ['baseline','gate_full','gate_zoom','gate_both','audit_full','audit_zoom']:
            for subset in ['all','complete','missing','available','unavailable']:
                rr=[r for r in rows if r['policy']==policy and (co=='all' or r['cohort']==co) and (subset=='all' or subset=='complete' and not r['missing'] or subset=='missing' and r['missing'] or subset=='available' and r['available'] or subset=='unavailable' and not r['available'])]
                metrics.append(dict(cohort=co,policy=policy,subset=subset,n=len(rr),**{x:sum(r[x] for r in rr) for x in ['available','correct','wrong','abstain','prior_correct','prior_wrong']}))
    for fn,data in [('decisions.csv',rows),('seams.csv',details),('metrics.csv',metrics)]:
        with (docs/fn).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','eval']);p.add_argument('--x',default='tmp09x');p.add_argument('--v',default='tmp09v');p.add_argument('--w',default='tmp09w');p.add_argument('--out',default='tmp09y');p.add_argument('--docs',default='docs/S09y');a=p.parse_args()
    if a.action=='prepare':prepare(a.x,a.v,a.w,a.out)
    else:evaluate(a.x,a.v,a.out,a.docs)
