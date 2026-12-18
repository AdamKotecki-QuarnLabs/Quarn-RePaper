"""Known-key digital seam diagnostic. No generated letters; only source crops."""
import argparse, csv, io, json, random, subprocess, zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SOURCES = ['D2/integral/D001.TIF', 'Ranca/p01.png']
SEED = 9021

def cuts(im):
    stream = io.BytesIO(); im.save(stream, format='PNG')
    tsv = subprocess.run(['tesseract','stdin','stdout','tsv'],input=stream.getvalue(),capture_output=True,check=True).stdout.decode()
    lines = defaultdict(list)
    for r in csv.DictReader(io.StringIO(tsv), delimiter='\t'):
        if r['text'].strip() and int(r['level']) == 5:
            lines[tuple(r[k] for k in ('block_num','par_num','line_num'))].append(tuple(int(r[k]) for k in ('left','top','width','height')))
    h = int(np.median([w[3] for ws in lines.values() for w in ws]))
    W, H, half = 13*h, int(1.9*h), max(1, int(.1*h))
    arr = np.asarray(im)
    found = []
    for line, ws in lines.items():
        if len(ws)<5: continue
        baseline = int(np.median([w[1]+w[3] for w in ws]))
        y = baseline-int(1.4*h)
        if y<0 or y+H>im.height: continue
        for a,b in zip(ws,ws[1:]):
            x = (a[0]+a[2]+b[0])//2
            if x-W<ws[0][0] or x+W>ws[-1][0]+ws[-1][2]: continue
            if x-W<0 or x+W>im.width: continue
            patch = arr[y:y+H,x-W:x+W]
            # Require equal binary blank bands, and actual text on both sides.
            if (patch[:,W-half:W+half]<140).any(): continue
            if min((patch[:,:W]<140).mean(),(patch[:,W:]<140).mean())<.025: continue
            found.append(dict(line=line,x=x,y=y,W=W,H=H,half=half,
                              gap=b[0]-a[0]-a[2],height=b[3],patch=patch.copy()))
    return found

def panel(out, left, rights, arm, half):
    W=left.shape[1]; H=left.shape[0]
    canvas=Image.new('RGB',(1260,350),'white')
    d=ImageDraw.Draw(canvas); font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
    for i,r in enumerate(rights):
        y=40+i*155
        pair=np.concatenate([left,r],axis=1)
        if arm=='local':
            n=half
            pair=pair[:,W-n:W+n]
            # Equal binary blank bands, local view contains original pixels, not text.
        if arm=='geometry': pair=np.full_like(pair,245)
        pix=Image.fromarray(pair)
        scale=min(1120/(2*W),110/H)
        # Keep identical source scale in each arm.
        pix=pix.resize((max(2,round(pix.width*scale)),round(H*scale)),Image.Resampling.NEAREST)
        x=650-pix.width//2
        canvas.paste(pix,(x,y))
        d.text((25,y+30),'AB'[i],font=font,fill='black')
        d.line((650,y-10,650,y-2),fill='#2563eb',width=3)
        d.line((650,y+pix.height+2,650,y+pix.height+10),fill='#2563eb',width=3)
        d.rectangle((x-1,y-1,x+pix.width,y+pix.height),outline='#a0a0a0',width=1)
    canvas.save(out)

def generate(source,out):
    rng=random.Random(SEED); out=Path(out)
    for arm in ['full','local','geometry']: (out/arm).mkdir(parents=True,exist_ok=True)
    records=[]
    with zipfile.ZipFile(source) as z:
        for src in SOURCES:
            im=Image.open(io.BytesIO(z.read(src))).convert('L')
            pool=cuts(im); rng.shuffle(pool); used=set()
            print(src,len(pool),flush=True)
            count=0
            for a in pool:
                if a['line'] in used: continue
                others=[b for b in pool if b['line']!=a['line'] and b['line'] not in used
                        and abs(b['gap']-a['gap'])<=max(2,a['half']*2)
                        and abs(b['height']-a['height'])<=max(2,a['H']*.15)]
                if not others: continue
                b=min(others,key=lambda b:(abs(b['gap']-a['gap']),abs(b['height']-a['height'])))
                used.update([a['line'],b['line']]); records.append((src,a,b)); count+=1
                if count==8: break
            if count!=8: raise ValueError(f'{src}: only {count} pairs')
    rng.shuffle(records); key=[]
    def emit(idx,rec,kind,answer=None,base=None):
        src,a,b=rec; W=a['W']; left=a['patch'][:,:W]
        true=a['patch'][:,W:]; false=b['patch'][:,W:]
        if kind=='identical': rights=[true,true]; answer='T'
        else:
            answer=answer or rng.choice('AB')
            rights=[true,false] if answer=='A' else [false,true]
        for arm in ['full','local','geometry']: panel(out/arm/f'{idx:02d}.png',left,rights,arm,a["half"])
        key.append(dict(id=idx,source=src,kind=kind,answer=answer,base=base,
                        a={k:v for k,v in a.items() if k!='patch'},b={k:v for k,v in b.items() if k!='patch'}))
    for i,r in enumerate(records,1): emit(i,r,'main')
    for i,b in enumerate([2,6,10,14],17): emit(i,records[b-1],'identical',base=b)
    for i,b in enumerate([3,7,11,15],21): emit(i,records[b-1],'swap',answer='B' if key[b-1]['answer']=='A' else 'A',base=b)
    (out/'key.json').write_text(json.dumps(key,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('out');a=p.parse_args();generate(a.source,a.out)
