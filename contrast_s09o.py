"""Generate anonymous paired panels, no reference read."""
from beam_s09n import engine,state,images,read,dump,load,ROOT
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def edges(b,row):
    st=state(row);coords={i:(x,y) for i,x,y in st}
    return {(a,c,axis,coords[c][0]-coords[a][0],coords[c][1]-coords[a][1]):w for a,c,axis,w,*_ in b.contacts(st)}
def diff(b,a,c):
    x,y=edges(b,a),edges(b,c)
    return set(x)-set(y),set(y)-set(x)
def layout(b,row):
    st=state(row);x0=min(x for _,x,y in st);y0=min(y for _,x,y in st)
    im=Image.new('RGB',(max(x+97 for _,x,y in st)-x0,max(y+len(b.img[i]) for i,x,y in st)-y0),'#142e44')
    for i,x,y in st:
        p=Image.fromarray(b.img[i][:,:,[2,1,0,3]])
        im.paste(p,(x-x0,y-y0),p)
    return im,x0,y0
def crop(b,row,e):
    im,x0,y0=layout(b,row)
    a,c,axis,*_=e;xy={i:(x-x0,y-y0) for i,x,y in state(row)}
    x,y=xy[a];u,v=xy[c];ha,hc=len(b.img[a]),len(b.img[c])
    if axis=='X':
        left=min(x,u);right=max(x+97,u+97);top=max(y,v)-20;bottom=min(y+ha,v+hc)+20
        if bottom<=top:top=min(y,v);bottom=max(y+ha,v+hc)
    else:
        left=min(x,u)-10;right=max(x+97,u+97)+10
        seam=(y+ha+v)//2 if y<v else (v+hc+y)//2
        top=seam-115;bottom=seam+115
    return im.crop((max(0,left),max(0,top),min(im.width,right),min(im.height,bottom)))
def chosen_edges(b,row,ds):
    w=edges(b,row)
    return sorted(ds,key=lambda e:(e[2]!='X',-w[e],e))[:2]
def panel(b,a,c,contrast,path):
    # All four context images have identical scale; all crops use one common scale <= 1.
    ims=[layout(b,r)[0] for r in (a,c)]
    scale=min(1.,300/max(z.width for z in ims),525/max(z.height for z in ims))
    sheet=Image.new('RGB',(1520,1350 if contrast else 650),'white');d=ImageDraw.Draw(sheet)
    font=ImageFont.truetype(FONT,28);small=ImageFont.truetype(FONT,18)
    def paste(im,cx,top,s):
        r=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.Resampling.LANCZOS)
        sheet.paste(r,(cx-r.width//2,top))
    for j,im in enumerate(ims):
        ox=j*760;d.text((ox+12,10),'AB'[j],font=font,fill='#142e44')
        for k,r in enumerate((im,im.rotate(180))):
            d.text((ox+105+340*k,48),str(k+1),font=small,fill='#142e44')
            paste(r,ox+190+340*k,76,scale)
    if contrast:
        ds=diff(b,a,c)
        crops=[[crop(b,r,e) for e in chosen_edges(b,r,delta or set(edges(b,r)))] for r,delta in zip((a,c),ds)]
        allc=[x for z in crops for x in z];s=min([1.]+[160/x.width for x in allc]+[620/x.height for x in allc])
        d.line((0,625,1520,625),fill='#b0b0b0',width=2)
        for j,z in enumerate(crops):
            ox=j*760;d.text((ox+12,643),'AB'[j]+' — contact details',font=small,fill='#142e44')
            if not z:d.text((ox+12,681),'No contact detail',font=small,fill='#142e44')
            for k,im in enumerate(z):
                for h,r in enumerate((im,im.rotate(180))):
                    cx=ox+95+190*(2*k+h);d.text((cx-55,680),f'{k+1}.{h+1}',font=small,fill='#142e44');paste(r,cx,710,s)
    sheet.save(path)
def prepare(folder,work):
    b=engine(folder);dark=[((a[:,:,2]<160)&(a[:,:,3]>0)).sum()/max(1,(a[:,:,3]>0).sum()) for a in b.img[::2]]
    exclude={39,107,109,154,162,170,81,130,159,179}
    rng=np.random.default_rng(2026121810);seeds=sorted(rng.choice([int(k) for k in np.argsort(dark)[-60:] if k not in exclude],12,replace=False).tolist())
    cases=[]
    for k in seeds:
        history=b.greedy(k,3,6);opts=b.expand([r['state'] for r in history[-1]])[:6]
        a=opts[0];others=[]
        for rank,c in enumerate(opts[1:],2):
            x,y=diff(b,a,c)
            if x or y:others.append((not any(e[2]=='X' for e in x|y),len(x)+len(y),rank,c))
        if not others:raise RuntimeError('No contrast')
        _,_,rank,c=min(others,key=lambda x:x[:3]);cases.append(dict(seed=k,rank=rank,top=a,alt=c,options=opts))
    dump(work/'cases.json',cases)
    specs=[(i,'main',int(rng.integers(2))) for i in range(len(cases))]
    controls=rng.choice(len(cases),4,replace=False).tolist()
    specs.extend((i,'swap',1-specs[i][2]) for i in controls)
    specs.extend((i,'same',int(rng.integers(2))) for i in controls)
    rng.shuffle(specs);mapping={}
    for j,(i,mode,rev) in enumerate(specs):
        tag=f'P{j+1:02d}';r=cases[i]
        a,c=(r['alt'],r['top']) if rev else (r['top'],r['alt'])
        if mode=='same':c=a
        mapping[tag]=dict(case=i,mode=mode,reverse=rev)
        for arm in ('global','contrast'):panel(b,a,c,arm=='contrast',work/arm/(tag+'.png'))
    dump(work/'mapping.json',mapping)
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
