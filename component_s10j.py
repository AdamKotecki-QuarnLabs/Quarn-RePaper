"""Reversible permutation components with two trust levels and semantic component selection."""
import argparse,json,itertools,random
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from PIL import Image,ImageDraw,ImageFont
from global_s10h import load_board,record
from local_s10f import group_inputs,edge_set,tile_images
from feedback_s10e import objective,render

def aligned(parent,child):
    if len(parent)==2 and np.count_nonzero(parent==child[::-1])>np.count_nonzero(parent==child):return child[::-1].copy()
    return child.copy()

def cycles(parent,child,n):
    """Match indistinguishable blank slots by minimum distance; decompose valid permutation."""
    p=parent.ravel();q=child.ravel();src={int(x):i for i,x in enumerate(p) if x!=n}
    target=np.empty(len(p),dtype=int)
    for j,x in enumerate(q):
        if x!=n:target[src[int(x)]]=j
    a=np.flatnonzero(p==n);b=np.flatnonzero(q==n)
    if len(a):
        cost=(a[:,None]//36!=b[None,:]//36)*20+abs(a[:,None]%36//6-b[None,:]%36//6)+abs(a[:,None]%6-b[None,:]%6)
        i,j=linear_sum_assignment(cost);target[a[i]]=b[j]
    seen=set();cc=[]
    for i in range(len(p)):
        if i in seen:continue
        c=[];j=i
        while j not in seen:
            seen.add(j);c.append(j);j=int(target[j])
        if len(c)>1:cc.append(tuple(c))
    return cc

def apply(parent,child,cc,selected):
    z=parent.copy();flat=z.reshape(-1);q=child.reshape(-1)
    for i in selected:
        c=list(cc[i]);flat[c]=q[c]
    if sorted(z.flat)!=sorted(parent.flat):raise ValueError('inventory changed')
    return z

def score(z,H,V,locks,mode):
    lost=len(locks-edge_set(z,len(H)-1));base=objective(z,H,V)
    return (base if mode=='hard' and not lost else -np.inf) if mode=='hard' else base-(4*lost if mode=='soft' else 0)

def balanced(p,z,n):
    return np.array_equal((p!=n).sum(axis=(1,2)),(z!=n).sum(axis=(1,2)))

def optimize(p,q,cc,H,V,locks,mode='soft',allowed=None,width=64):
    ii=list(range(len(cc))) if allowed is None else list(allowed)
    # Exact when feasible; deterministic width-64 beam otherwise, parent always eligible.
    if len(ii)<=12:pool=[tuple(i for i,yes in zip(ii,bits) if yes) for bits in itertools.product((0,1),repeat=len(ii))]
    else:
        pool=[()]
        for i in ii:
            pool=sorted(set(pool+[s+(i,) for s in pool]),key=lambda s:(-score(apply(p,q,cc,s),H,V,locks,mode),s))[:width]
        pool.append(())
    seq=max((s for s in pool if balanced(p,apply(p,q,cc,s),len(H)-1)),key=lambda s:(score(apply(p,q,cc,s),H,V,locks,mode),-len(s),tuple(-i for i in s)))
    return apply(p,q,cc,seq),seq

def panel(p,q,cc,i,tiles,path):
    z=apply(p,q,cc,[i]);pages=len(p);w=1080;h=1440
    im=Image.new('RGB',(2*w,pages*h+70),'#e1e9f1');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
    for k,(b,label) in enumerate([(p,'BEFORE'),(z,'AFTER')]):
        d.text((k*w+16,10),label,font=font,fill='#143b78')
        for pg in range(pages):
            for y,row in enumerate(b[pg]):
                for x,v in enumerate(row):
                    xx=k*w+x*180;yy=70+pg*h+y*240
                    im.paste(tiles[int(v)],(xx,yy))
                    if pg*36+y*6+x in cc[i]:d.rectangle((xx,yy,xx+179,yy+239),outline='#228da9',width=3)
    im.save(path)

def stage(inventory,pred,ocr,initial,candidates,out,mapping):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);m=json.loads(Path(candidates).read_text());diag={};res=[]
    for g in 'ABC':
        inv,ids,ori,H,V,p,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids);locks=edge_set(p,n)&acc
        opts=[(k,aligned(p,load_board(l,ids))) for k,l in m[g].items()];changed=[(k,q) for k,q in opts if not np.array_equal(p,q)]
        if not changed:changed=[('PARENT',p)]
        # Keep parent and all full candidates as possible parents for component search.
        best={}
        for mode,arm in [('hard',41),('soft',42),('none',43)]:
            v=[]
            for label,q in changed:
                cc=cycles(p,q,n);z,s=optimize(p,q,cc,H,V,locks,mode)
                v.append((score(z,H,V,locks,mode),label,z,s,cc))
            _,label,z,s,cc=max(v,key=lambda x:(x[0],x[1]));best[mode]=(label,z,s,cc)
            res.append(record(g,arm,1,z,ids,H,V))
        # Unmodified comparison and one challenger chosen by predeclared soft whole-board score.
        label,q=max(changed,key=lambda t:(score(t[1],H,V,locks,'soft'),t[0]));cc=cycles(p,q,n)
        rank=sorted((i for i in range(len(cc)) if balanced(p,apply(p,q,cc,[i]),n)),key=lambda i:(-score(apply(p,q,cc,[i]),H,V,locks,'soft'),i))
        display=rank[:5];tiles=tile_images(inv,ori,Path(inventory).parent)
        order=display.copy();random.Random(61250+ord(g)).shuffle(order)
        mp={k:i for k,i in zip('UVWXY',order)}
        for k,i in mp.items():panel(p,q,cc,i,tiles,out/f'{g}_{k}.png')
        control,s=optimize(p,q,cc,H,V,locks,'soft',display)
        res.append(record(g,44,1,control,ids,H,V))
        res.append(record(g,40,1,max(opts,key=lambda x:(objective(x[1],H,V),x[0]))[1],ids,H,V))
        res.append(record(g,45,1,q,ids,H,V))
        diag[g]={'challenger':label,'cycles':[list(c) for c in cc],'labels':mp,'locks':len(locks),'full_search':{k:{'label':v[0],'selected':list(v[2]),'cycle_count':len(v[3])}for k,v in best.items()},'restricted_control':list(s)}
    Path(mapping).write_text(json.dumps(diag,indent=2));Path(mapping+'.controls.json').write_text(json.dumps(res,indent=2))

def decide(inventory,pred,ocr,initial,candidates,mapping,choices,out,finalmap):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    m=json.loads(Path(candidates).read_text());mp=json.loads(Path(mapping).read_text());ch=json.loads(Path(choices).read_text());res=json.loads(Path(mapping+'.controls.json').read_text());final={}
    for g in 'ABC':
        inv,ids,ori,H,V,p,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids);locks=edge_set(p,n)&acc;d=mp[g]
        q=p if d['challenger']=='PARENT' else aligned(p,load_board(m[g][d['challenger']],ids))
        cc=[tuple(c) for c in d['cycles']]
        approved=[i for k,i in d['labels'].items() if ch.get(g,{}).get(k,{}).get('decision')=='IMPROVE']
        # Actual accepted subset selected by joint soft score, not by independent scoring.
        z,ss=optimize(p,q,cc,H,V,locks,'soft',approved)
        res.append(record(g,46,1,z,ids,H,V))
        d.update(approved=approved,applied=list(ss),lost_locks=len(locks-edge_set(z,n)))
        # Retain parent, best full, best hard/soft, semantic partial. No duplicate images.
        boardpool=[(0,p)]
        for arm in [40,41,42,46,43,44,45]:
            l=next(x for x in res if x['group']==g and x['arm']==arm);b=load_board(l,ids)
            if not any(np.array_equal(b,v) for _,v in boardpool):boardpool.append((arm,b))
            if len(boardpool)==5:break
        order=list(range(len(boardpool)));random.Random(61251+ord(g)).shuffle(order);final[g]={}
        for k,i in zip('UVWXY',order):
            arm,b=boardpool[i];final[g][k]=dict(record(g,47,i+1,b,ids,H,V),source_arm=arm)
            render(b,ids,inv,ori,Path(inventory).parent,out/f'{g}_{k}')
    Path(finalmap).write_text(json.dumps(final,indent=2));Path(finalmap+'.layouts.json').write_text(json.dumps(res,indent=2));Path(finalmap+'.summary.json').write_text(json.dumps(mp,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    for name,args in [('stage',['inventory','pred','ocr','initial','candidates','out','mapping']),('decide',['inventory','pred','ocr','initial','candidates','mapping','choices','out','finalmap'])]:
        q=sub.add_parser(name)
        for k in args:q.add_argument(k)
    a=vars(p.parse_args());cmd=a.pop('cmd');globals()[cmd](**a)
