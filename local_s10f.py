"""Blind row-shift verification, exact geometric control, protected repair selection."""
import argparse,json,random,itertools
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from feedback_s10e import read,matrices,render,objective
from collections import defaultdict

def group_inputs(inventory,pred,ocr,layouts,g):
    inv=[r for r in read(inventory) if r['group']==g];ids=[r['id'] for r in inv];ix={i:k for k,i in enumerate(ids)}
    oc=read(ocr);ori={r['id']:int(r['ori']) for r in oc};pp=[r for r in read(pred) if r['group']==g]
    H,V=matrices(ids,pp);n=len(ids)
    l=next(x for x in json.loads(Path(layouts).read_text()) if x['group']==g and x['arm']==3 and x['rank']==1)
    b=np.array([[[n if i is None else ix[i] for i in row] for row in p]for p in l['boards']])
    acc=set((ix[r['from_id']],r['direction'],ix[r['to_id']]) for r in pp if r['accepted']=='1')
    return inv,ids,ori,H,V,b,acc

def edge_set(b,n):
    edges=set()
    for pg in b:
        for i,row in enumerate(pg):
            for j,a in enumerate(row):
                if a==n:continue
                for d,dy,dx in [('RIGHT',0,1),('DOWN',1,0)]:
                    if i+dy<6 and j+dx<6 and pg[i+dy,j+dx]!=n:edges.add((int(a),d,int(pg[i+dy,j+dx])))
    return edges

def shifted(b,ss):
    c=b.copy()
    for y,s in enumerate(ss):c[0,y]=np.roll(c[0,y],s)
    return c

def geometry_dp(b,H,V):
    # Exact maximum of the same pairwise objective over 6^6 cyclic row shifts.
    rows=np.array([[np.roll(row,s) for s in range(6)] for row in b[0]])
    h=H[rows[:,:,:-1],rows[:,:,1:]].sum(axis=2)
    val=h[0].copy();back=[]
    for y in range(1,6):
        vv=V[rows[y-1,:,None,:],rows[y,None,:,:]].sum(axis=2)
        q=val[:,None]+vv
        back.append(np.argmax(q,axis=0));val=h[y]+np.max(q,axis=0)
    seq=[int(np.argmax(val))]
    for a in reversed(back):seq.append(int(a[seq[-1]]))
    return list(reversed(seq))

def protected(b,proposal,locks,H,V):
    # Exhaustively evaluate all subsets of the six independent semantic proposals.
    active=[i for i,s in enumerate(proposal) if s]
    best=None
    for bits in itertools.product((0,1),repeat=len(active)):
        seq=[0]*6
        for i,yes in zip(active,bits):
            if yes:seq[i]=proposal[i]
        candidate=shifted(b,seq)
        if not locks<=edge_set(candidate,len(H)-1):continue
        score=(sum(bits),objective(candidate,H,V),tuple(-x for x in seq))
        if best is None or score>best[0]:best=(score,seq)
    return best[1]

def tile_images(inv,ori,root):
    tiles={}
    for i,r in enumerate(inv):
        a=np.array(Image.open(root/r['image']).convert('RGB'));m=np.array(Image.open(root/r['mask']).convert('L'));a[m<128]=0
        z=Image.fromarray(a)
        if ori[r['id']]:z=z.rotate(180)
        tiles[i]=z.resize((180,240))
    tiles[len(inv)]=Image.new('RGB',(180,240),'#b9c9dc')
    return tiles

def panels(inventory,pred,ocr,layouts,out,mapping):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    root=Path(inventory).parent;mp={}
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,layouts,g)
        tiles=tile_images(inv,ori,root);mp[g]={}
        for y in range(6):
            order=list(range(6));random.Random(61231+ord(g)*10+y).shuffle(order)
            mp[g][str(y+1)]={k:s for k,s in zip('UVWXYZ',order)}
            panel=Image.new('RGB',(1130,6*250),'#edf1f5');d=ImageDraw.Draw(panel)
            for i,(label,s) in enumerate(zip('UVWXYZ',order)):
                d.text((4,i*250+100),label,font=font,fill='#143b78')
                for j,k in enumerate(np.roll(b[0,y],s)):panel.paste(tiles[int(k)],(45+j*180,i*250))
            panel.save(out/f'{g}_row{y+1}.png')
    Path(mapping).write_text(json.dumps(mp,indent=2))

def run(inventory,pred,ocr,layouts,mapping,choices,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False);mp=json.loads(Path(mapping).read_text());ch=json.loads(Path(choices).read_text());res=[];summary={}
    for g in 'AB':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,layouts,g);n=len(ids)
        proposal=[]
        for y in range(1,7):
            a=ch.get(g,{}).get(str(y),{})
            lab=a.get('choice','NONE') if isinstance(a,dict) else a
            proposal.append(mp[g][str(y)].get(lab,0))
        locks=edge_set(b,n)&acc
        geom=geometry_dp(b,H,V);safe=protected(b,proposal,locks,H,V)
        summary[g]=dict(proposed=proposal,protected=safe,geometry=geom,locks=len(locks))
        for arm,seq in [(7,geom),(8,proposal),(9,safe)]:
            c=shifted(b,seq)
            lost=len(locks-edge_set(c,n));summary[g][str(arm)]={'lost_locks':lost,'objective':objective(c,H,V)}
            assert sorted(c.flat)==sorted(b.flat)
            res.append(dict(group=g,arm=arm,rank=1,objective=objective(c,H,V),boards=[[[None if i==n else ids[i] for i in row]for row in p]for p in c]))
            render(c,ids,inv,ori,Path(inventory).parent,out/f'{g}_w{arm}')
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'local_summary.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    for name,args in [('panels',['inventory','pred','ocr','layouts','out','mapping']),('run',['inventory','pred','ocr','layouts','mapping','choices','out'])]:
        q=sub.add_parser(name)
        for k in args:q.add_argument(k)
    a=vars(p.parse_args());cmd=a.pop('cmd');(panels if cmd=='panels' else run)(**a)
