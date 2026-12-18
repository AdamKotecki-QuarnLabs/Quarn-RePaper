"""Five candidates and open-set rejection, known digitally cut raster origin."""
import argparse,csv,io,json,random,subprocess,zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
SEED=9031
SOURCES=['D2/integral/D001.TIF','Ranca/p01.png','2col.png','eurotext.tif']
LABELS='ABCDE'

def pool(im):
    stream=io.BytesIO();im.save(stream,format='PNG')
    txt=subprocess.run(['tesseract','stdin','stdout','tsv'],input=stream.getvalue(),capture_output=True,check=True).stdout.decode()
    lines=defaultdict(list)
    for r in csv.DictReader(io.StringIO(txt),delimiter='\t'):
        if r['text'].strip() and int(r['level'])==5:
            lines[tuple(r[k] for k in ('block_num','par_num','line_num'))].append(tuple(int(r[k]) for k in ('left','top','width','height')))
    arr=np.asarray(im)
    h=int(np.median([w[3] for ws in lines.values() for w in ws]))
    W,H,n=10*h,int(1.9*h),max(2,round(.65*h))
    found=defaultdict(list)
    for line,ws in lines.items():
        if len(ws)<4:continue
        y=int(np.median([w[1]+w[3] for w in ws]))-int(1.4*h)
        if y<0 or y+H>im.height:continue
        lo=max(ws[0][0]+W,W);hi=min(ws[-1][0]+ws[-1][2]-W,im.width-W)
        if lo>=hi:continue
        cand=[]
        for a,b in zip(ws,ws[1:]):
            if b[0]-a[0]-a[2]>=2:cand.append(((a[0]+a[2]+b[0])//2,'gap'))
        for x,t,w,wh in ws:
            for xx in range(x+max(2,h//6),x+w-max(2,h//6),max(1,h//6)):
                cand.append((xx,'ink'))
        for x,kind in cand:
            if not lo<=x<=hi:continue
            p=arr[y:y+H,x-W:x+W]
            ink=p<140
            overlap=(ink[:,W-1]&ink[:,W]).sum()
            if kind=='ink' and overlap<max(1,h//9):continue
            if kind=='gap' and ink[:,W-1:W+1].any():continue
            if min(ink[:,:W].mean(),ink[:,W:].mean())<.025:continue
            found[kind].append(dict(line=line,x=x,y=y,W=W,H=H,n=n,patch=p.copy()))
    return found

def local_distance(a,b):
    n=a['n'];W=a['W'];aa=a['patch'][:,W:W+n]<140;bb=b['patch'][:,W:W+n]<140
    return float(np.mean(aa!=bb))

def seam_cost(l,r):
    a=l[:,-1]<140;b=r[:,0]<140
    return float(np.mean(a!=b))

def read_ocr(img):
    buf=io.BytesIO();Image.fromarray(img).save(buf,format='PNG')
    # OCR on each assembled candidate, not on ground-truth full page.
    return subprocess.run(['tesseract','stdin','stdout','--psm','7'],input=buf.getvalue(),capture_output=True,check=True).stdout.decode().strip()

def panel(path,left,rights,arm,n):
    H,W=left.shape
    scale=min(1060/(2*W),100/H)
    canvas=Image.new('RGB',(1200,680),'white');d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    for i,r in enumerate(rights):
        both=np.concatenate([left,r],axis=1)
        if arm=='local':both=both[:,W-n:W+n]
        pic=Image.fromarray(both).resize((max(2,round(both.shape[1]*scale)),round(H*scale)),Image.Resampling.NEAREST)
        x=625-pic.width//2;y=15+i*133
        canvas.paste(pic,(x,y+8))
        d.text((25,y+35),LABELS[i],font=font,fill='black')
        d.line((625,y,625,y+6),fill='#2563eb',width=3)
        d.line((625,y+pic.height+10,625,y+pic.height+16),fill='#2563eb',width=3)
        d.rectangle((x-1,y+7,x+pic.width,y+pic.height+8),outline='#a0a0a0',width=1)
    canvas.save(path)

def generate(pack,extra,out):
    out=Path(out);extra=Path(extra);rng=random.Random(SEED)
    for arm in ['full','local','ocr']:(out/arm).mkdir(parents=True,exist_ok=True)
    records=[]
    with zipfile.ZipFile(pack) as z:
        for src in SOURCES:
            im=Image.open(io.BytesIO(z.read(src)) if src in z.namelist() else extra/src).convert('L')
            p=pool(im);print(src,{k:len(v) for k,v in p.items()},flush=True)
            used=set()
            for kind,missing in [('gap',False),('ink',False),('ink',False),('gap',False),('ink',True)]:
                candidates=p[kind].copy();rng.shuffle(candidates)
                for a in candidates:
                    if a['line'] in used:continue
                    other=sorted((b for b in candidates if b['line']!=a['line']),key=lambda b:local_distance(a,b))
                    neg=[];seen={a['line']}
                    for b in other:
                        if b['line'] in seen:continue
                        if np.array_equal(a['patch'][:,a['W']:],b['patch'][:,b['W']:]):continue
                        seen.add(b['line']);neg.append(b)
                        if len(neg)==(5 if missing else 4):break
                    if len(neg)!=(5 if missing else 4):continue
                    used.add(a['line']); options=neg if missing else [a]+neg;rng.shuffle(options)
                    label='N' if missing else LABELS[next(i for i,b in enumerate(options) if a is b)]
                    records.append((src,kind,a,options,label));break
                else:raise ValueError((src,kind,'not enough lines'))
    rng.shuffle(records);key=[]
    for i,(src,kind,a,options,label) in enumerate(records,1):
        W=a['W'];left=a['patch'][:,:W];rights=[b['patch'][:,W:] for b in options]
        for arm in ['full','local']:panel(out/arm/f'{i:02d}.png',left,rights,arm,a['n'])
        lines={l:read_ocr(np.concatenate([left,r],axis=1)) for l,r in zip(LABELS,rights)}
        (out/'ocr'/f'{i:02d}.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2))
        costs=[seam_cost(left,r) for r in rights]
        key.append(dict(id=i,source=src,kind=kind,answer=label,anchor={k:v for k,v in a.items() if k!='patch'},
            options=[{k:v for k,v in b.items() if k!='patch'} for b in options],costs=costs,
            local_distances=[local_distance(a,b) for b in options]))
    (out/'key.json').write_text(json.dumps(key,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('pack');p.add_argument('extra');p.add_argument('out');a=p.parse_args();generate(a.pack,a.extra,a.out)
