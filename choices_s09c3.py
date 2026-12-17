"""Five-way local test. Same slot across pages, no inter-piece gap, known alignment."""
from trial_s09c3 import *
from shred_s09 import contacts
from collections import Counter

def build_choices(pdf, dest):
    dest.mkdir(exist_ok=True,parents=True)
    imgs=list(pages(pdf));m=maskmap(imgs[0].shape)
    rows=list(csv.DictReader((OUT/'key.csv').open()))
    lut={(int(r['doc'][1:])-1,int(r['piece'])):int(r['label']) for r in rows}
    pairs=Counter()
    for d,a,b,n in contacts(m):
        if d=='x':pairs[int(a),int(b)]+=int(n)
    crops={k:(x,y,r) for k,x,y,r in pieces(m)}
    slots=[]
    for (a,b),length in sorted(pairs.items()):
        if length<190:continue
        x,y,m1=crops[a];u,v,m2=crops[b]
        mid=(max(y,v)+min(y+len(m1),v+len(m2)))//2
        y0=mid-84;x0=(u+x+m1.shape[1])//2-39
        pix=m[y0:y0+168,x0:x0+78]
        if pix.shape!=(168,78) or not np.all((pix==a)|(pix==b)):continue
        if not (np.all(pix[:,0]==a) and np.all(pix[:,-1]==b)):continue
        seam=(pix==a).sum(axis=1)
        if not np.all((pix==a)==(np.arange(78)<seam[:,None])):continue
        slots.append((a,b,x0,y0,seam))
    rng=np.random.default_rng(97412)
    tasks=[];used=set()
    yy=np.arange(168)
    for i in range(10):
        n=0
        for j in rng.permutation(len(slots)):
            a,b,x,y,seam=slots[j]
            if {a,b}&used or (i,a) not in lut or (i,b) not in lut:continue
            chunk=[im[y:y+168,x:x+78] for im in imgs]
            left=chunk[i][yy,seam-1].astype(float)
            ok=[r for r in range(10) if (r,b) in lut and ((chunk[r]<150)&(np.arange(78)>=seam[:,None])).sum()>100]
            if i not in ok or len(ok)<6 or (left<150).sum()<5:continue
            other=rng.choice([r for r in ok if r!=i],4 if n<3 else 5,replace=False).tolist()
            options=other+([i] if n<3 else []);rng.shuffle(options)
            truth='ABCDE'[options.index(i)] if i in options else '-'
            previews=[np.where(np.arange(78)<seam[:,None],chunk[i],chunk[r]) for r in options]
            dist=[round(float(abs(left-chunk[r][yy,seam]).mean()),4) for r in options]
            key=dict(doc=i+1,left=lut[i,a],right=lut[i,b],truth=truth,x=x,y=y,
                     **{k:lut[r,b] for k,r in zip('ABCDE',options)},
                     **{'mad_'+k:v for k,v in zip('ABCDE',dist)})
            tasks.append((previews,key));used.update([a,b]);n+=1
            if n==4:break
        assert n==4
    rng.shuffle(tasks)
    font=ImageFont.truetype(FONT,26)
    hashes={};data=[]
    for j,(images,key) in enumerate(tasks):
        if j%5==0:
            board=Image.new('RGB',(1160,1860),'#142E44');dr=ImageDraw.Draw(board)
            for k,c in enumerate('ABCDE'):dr.text((175+217*k,26),c,font=font,fill='white',anchor='mm')
        data.append(dict(id=j+1,**key))
        y=53+j%5*360
        dr.text((34,y+161),str(j+1),font=font,fill='#98E8D3',anchor='mm')
        for k,r in enumerate(images):
            x=175+217*k
            board.paste(Image.fromarray(r).resize((156,336),Image.Resampling.NEAREST),(x-78,y))
            dr.rectangle((x-2,y-6,x+2,y-1),fill='#98E8D3')
        if j%5==4:
            name=f'{1+j//5:02d}.png'
            board.save(dest/name);hashes[name]=sha(dest/name)
    savecsv(OUT/'choices.csv',data)
    (OUT/'choices.json').write_text(json.dumps(hashes,indent=2)+'\n')
if __name__=='__main__':build_choices(*map(Path,sys.argv[1:]))
