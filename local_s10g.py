"""Full within-row permutation experiment; contextual panels; exact protected DP."""
import argparse,itertools,json,random
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from local_s10f import group_inputs,edge_set,tile_images
from feedback_s10e import objective,render

def permutations(row):
    return np.array(sorted(set(itertools.permutations(map(int,row)))))

def row_locks(row,locks):
    rr=set(map(int,row))
    return [(a,d,b) for a,d,b in locks if a in rr and d=='RIGHT']

def hvalid(row,locks):
    return all(any(a==x and b==y for x,y in zip(row,row[1:])) for a,_,b in locks)

def exact(rows,H,V,locks=(),parent=None):
    """Exact maximum over the Cartesian product; optional mandatory parent edges."""
    vals=[];back=[]
    for y,r in enumerate(rows):
        h=H[r[:,:-1],r[:,1:]].sum(axis=1)
        if locks:
            hl=row_locks(parent[y],locks)
            h=np.where([hvalid(v,hl) for v in r],h,-np.inf)
        if y:
            q=vals[-1][:,None]+V[rows[y-1][:,None,:],r[None,:,:]].sum(axis=2)
            if locks:
                for a,d,b in locks:
                    if d=='DOWN' and a in parent[y-1] and b in parent[y]:
                        ok=((rows[y-1][:,None,:]==a)&(r[None,:,:]==b)).any(axis=2)
                        q=np.where(ok,q,-np.inf)
            back.append(q.argmax(axis=0));h=h+q.max(axis=0)
        vals.append(h)
    ix=[int(vals[-1].argmax())]
    for b in back[::-1]:ix.append(int(b[ix[-1]]))
    return np.array([r[i] for r,i in zip(rows,ix[::-1])])[None,:,:]

def proposals(b,H,V,locks):
    rows=[permutations(r) for r in b[0]]
    geom=exact(rows,H,V)
    safe=exact(rows,H,V,locks,b[0])
    out=[]
    for y,r in enumerate(rows):
        base=b[0,y];score=H[r[:,:-1],r[:,1:]].sum(axis=1)
        if y:score+=V[b[0,y-1],r].sum(axis=1)
        if y<5:score+=V[r,b[0,y+1]].sum(axis=1)
        candidates=[base,safe[0,y],geom[0,y]]+[r[k] for k in np.argsort(-score,kind='stable')[:5]]
        unique=[]
        for c in candidates:
            if not any(np.array_equal(c,u) for u in unique):unique.append(c)
            if len(unique)==3:break
        out.append(unique)
    return geom,safe,out

def select(b,proposal,locks,H,V):
    """Choose maximum number of accepted proposals without losing parent locks."""
    best=None
    for bits in itertools.product((0,1),repeat=6):
        c=b.copy()
        for y,yes in enumerate(bits):
            if yes:c[0,y]=proposal[0,y]
        if not locks<=edge_set(c,len(H)-1):continue
        count=sum(not np.array_equal(c[0,y],b[0,y]) for y in range(6))
        s=(count,objective(c,H,V),bits)
        if best is None or s>best[0]:best=s,c
    return best[1]

def run_panels(inventory,pred,ocr,layouts,out,mapping):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);mp={}
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,layouts,g)
        locks=edge_set(b,len(ids))&acc
        geom,safe,opts=proposals(b,H,V,locks);tiles=tile_images(inv,ori,Path(inventory).parent)
        mp[g]={}
        for y,candidates in enumerate(opts):
            alternatives=candidates[1:];random.Random(61238+ord(g)*10+y).shuffle(alternatives)
            options=[('BEFORE',candidates[0])]+list(zip('XY',alternatives))
            mp[g][str(y+1)]={lab:[int(x) for x in row] for lab,row in options}
            # Show bottom/top portions of adjacent unchanged rows; row itself full height.
            panel=Image.new('RGB',(1160,len(options)*440),'#e1e9f1');d=ImageDraw.Draw(panel)
            for k,(lab,row) in enumerate(options):
                t=k*440;d.text((8,t+185),lab,font=font,fill='#143b78')
                for j,i in enumerate(row):
                    x=80+j*180
                    if y:panel.paste(tiles[int(b[0,y-1,j])].crop((0,150,180,240)),(x,t))
                    panel.paste(tiles[int(i)],(x,t+90))
                    if y<5:panel.paste(tiles[int(b[0,y+1,j])].crop((0,0,180,90)),(x,t+330))
                for yy in (t+89,t+329):d.line((80,yy,1159,yy),fill='#3187af',width=2)
            panel.save(out/f'{g}_row{y+1}.png')
    Path(mapping).write_text(json.dumps(mp,indent=2))

def run(inventory,pred,ocr,layouts,mapping,choices,out):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    mp=json.loads(Path(mapping).read_text());ch=json.loads(Path(choices).read_text());res=[];summary={}
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,layouts,g);n=len(ids)
        locks=edge_set(b,n)&acc
        geom,safe,opts=proposals(b,H,V,locks);p=b.copy()
        for y in range(6):
            a=ch.get(g,{}).get(str(y+1),'BEFORE');lab=a.get('choice','BEFORE') if isinstance(a,dict) else a
            p[0,y]=mp[g][str(y+1)].get(lab,mp[g][str(y+1)]['BEFORE'])
        protected=select(b,p,locks,H,V)
        summary[g]={'locks':len(locks),'permutations_per_row':[len(permutations(row)) for row in b[0]]}
        for arm,c in [(12,geom),(13,safe),(14,p),(15,protected)]:
            assert sorted(c.flat)==sorted(b.flat)
            summary[g][str(arm)]={'lost_locks':len(locks-edge_set(c,n)),'changed_rows':int(np.any(c!=b,axis=2).sum()),'objective':objective(c,H,V)}
            res.append(dict(group=g,arm=arm,rank=1,objective=objective(c,H,V),boards=[[[None if i==n else ids[i] for i in row]for row in page]for page in c]))
            render(c,ids,inv,ori,Path(inventory).parent,out/f'{g}_w{arm}')
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'local_summary.json').write_text(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    for name,args in [('panels',['inventory','pred','ocr','layouts','out','mapping']),('run',['inventory','pred','ocr','layouts','mapping','choices','out'])]:
        q=sub.add_parser(name)
        for k in args:q.add_argument(k)
    a=vars(p.parse_args());cmd=a.pop('cmd');(run_panels if cmd=='panels' else run)(**a)
