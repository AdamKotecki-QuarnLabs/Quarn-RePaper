"""Warm-start chain candidates, blind semantic ranking and independent changed-edge gate."""
import argparse,json,random,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from global_s10h import load_board,record,build_pool,uniq
from local_s10f import group_inputs,edge_set,tile_images
from feedback_s10e import objective,render,read
from chain_s10h import cautious

def warm(parents,H,V,out,exe,steps=40000,rounds=2):
    out=Path(out);inp=out.with_suffix('.in');states=out.with_suffix('.states')
    n=len(H)-1
    with inp.open('w') as f:
        f.write(f'{n} 2 {steps} {rounds} 6205\n')
        for m in (H,V):np.savetxt(f,m,fmt='%.8f')
        f.write(f'{len(parents)}\n')
        for b in parents:f.write(' '.join(map(str,b.flat))+'\n')
    subprocess.run([str(Path(exe).resolve()),str(inp),str(states)],check=True)
    return [np.array([int(x) for x in l.split()[2:]]).reshape(2,6,6) for l in states.read_text().splitlines()]

def stage(inventory,pred,ocr,initial,hyp,out,mapfile,exe):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);m={};control=[];data=json.loads(Path(initial).read_text());diag={}
    for g in 'ABC':
        inv,ids,ori,H,V,b,acc=group_inputs(inventory,pred,ocr,initial,g)
        parents=[load_board(l,ids) for l in data if l['group']==g and l['arm']==3]
        locks=edge_set(b,len(ids))&acc
        if g!='C':
            opts=build_pool(parents,H,V,locks,2)
            geo=uniq(opts,H,V,3)
        else:
            pp=[r for r in read(pred) if r['group']=='C'];hh=[r for r in read(hyp) if r['group']=='C']
            cc=cautious(ids,pp,hh);ix={i:k for k,i in enumerate(ids)}
            h=H.copy()
            for c in cc:
                for a,z in zip(c,c[1:]):h[ix[a],ix[z]]+=2.
            work=Path(mapfile).parent
            geo=warm(parents,H,V,work/'warm_geo',exe);bonus=warm(parents,h,V,work/'warm_chain',exe)
            # Same initial parent and both warm-start branches represented.
            opts=[]
            for z in [b,geo[0],bonus[0],geo[1],bonus[1],geo[2],bonus[2]]:
                if not any(np.array_equal(z,x) for x in opts):opts.append(z)
                if len(opts)==5:break
            diag['chains']=cc
            diag['warm_geometry']=[record(g,31,k+1,z,ids,H,V) for k,z in enumerate(geo)]
            diag['warm_chain']=[record(g,32,k+1,z,ids,H,V) for k,z in enumerate(bonus)]
        m[g]={}
        order=list(range(len(opts)));random.Random(61244+ord(g)).shuffle(order)
        for label,k in zip('UVWXY',order):
            z=opts[k];m[g][label]=record(g,30,k+1,z,ids,H,V)
            # Full page images; for C keep both separate to avoid unreadable text.
            render(z,ids,inv,ori,Path(inventory).parent,out/f'{g}_{label}')
        control.extend(record(g,33,k+1,z,ids,H,V) for k,z in enumerate(geo))
    Path(mapfile).write_text(json.dumps(m,indent=2));Path(mapfile+'.control.json').write_text(json.dumps(control,indent=2));Path(mapfile+'.chain.json').write_text(json.dumps(diag,indent=2))

def changes(parent,child,n):
    a=edge_set(parent,n);b=edge_set(child,n);return a-b,b-a

def contact_sheet(tiles,edges,filename,title):
    # All edge pairs shown, crop just around contact for vertical, full tiles for horizontal.
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
    edges=sorted(edges)
    for k in range(0,len(edges),12):
        batch=edges[k:k+12];im=Image.new('RGB',(1120,48+260*((len(batch)+2)//3)),'#edf2f7');d=ImageDraw.Draw(im);d.text((12,8),title+f' | {k+1}–{k+len(batch)} / {len(edges)}',font=font,fill='#17324a')
        for j,(a,direction,b) in enumerate(batch):
            x=8+(j%3)*370;y=45+(j//3)*260
            d.text((x,y),f'{k+j+1}  {direction}',font=font,fill='#17324a')
            if direction=='RIGHT':
                im.paste(tiles[a],(x,y+20));im.paste(tiles[b],(x+180,y+20))
                d.line((x+180,y+20,x+180,y+259),fill='#2b91ac',width=1)
            else:
                im.paste(tiles[a].crop((0,120,180,240)),(x+90,y+20));im.paste(tiles[b].crop((0,0,180,120)),(x+90,y+140))
                d.line((x+90,y+140,x+269,y+140),fill='#2b91ac',width=1)
        im.save(Path(filename).with_name(Path(filename).stem+f'_{k//12+1}.png'))

def panel(inventory,pred,ocr,initial,mapfile,choices,out,summary):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);m=json.loads(Path(mapfile).read_text());ch=json.loads(Path(choices).read_text());diag={}
    for g in 'ABC':
        inv,ids,ori,H,V,p,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
        order=ch[g]['ranking'];assert len(order)==min(3,len(m[g])) and len(set(order))==len(order) and set(order)<=set(m[g])
        challenge=next((k for k in order if not np.array_equal(load_board(m[g][k],ids),p)),order[0])
        b=load_board(m[g][challenge],ids);lost,added=changes(p,b,n)
        locks=edge_set(p,n)&acc
        diag[g]={'label':challenge,'primary':order[0],'lost':len(lost),'added':len(added),'lost_locks':len(lost&locks),'locks':len(locks),'unchanged':bool(np.array_equal(p,b))}
        if lost or added:
            tiles=tile_images(inv,ori,Path(inventory).parent)
            contact_sheet(tiles,lost,out/f'{g}_BEFORE.png',f'{g} BEFORE — removed contacts')
            contact_sheet(tiles,added,out/f'{g}_AFTER.png',f'{g} AFTER — new contacts')
    (out/'README.txt').write_text('Each BEFORE panel shows removed contacts; AFTER shows added contacts. Compare only visually. Missing group means no changed contacts. No candidate maps, scores or keys are supplied.')
    Path(summary).write_text(json.dumps(diag,indent=2))
def gate_decision(lost_locks,changed_contacts,unchanged,vote):
    return lost_locks==0 and (unchanged or (changed_contacts>0 and vote=="IMPROVE"))

def choose(inventory,pred,ocr,initial,mapfile,choices,audit,summary,out):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);m=json.loads(Path(mapfile).read_text());ch=json.loads(Path(choices).read_text());au=json.loads(Path(audit).read_text());s=json.loads(Path(summary).read_text());res=[]
    for g in 'ABC':
        inv,ids,ori,H,V,p,acc=group_inputs(inventory,pred,ocr,initial,g);n=len(ids)
        z=load_board(m[g][ch[g]['ranking'][0]],ids);challenge=load_board(m[g][s[g]['label']],ids)
        lock_safe=s[g]['lost_locks']==0
        # A no-contact change may still alter placement; the independent seam verifier is not evidence for it.
        changed_contacts=s[g]['lost']+s[g]['added']
        vote=au.get(g,{}).get('decision','ABSTAIN')
        passed=gate_decision(s[g]['lost_locks'],changed_contacts,s[g]['unchanged'],vote)
        primary_is_challenge=s[g]['primary']==s[g]['label']
        primary_lock_safe=lock_safe if primary_is_challenge else True
        primary_pass=passed if primary_is_challenge else True
        for arm,b in [(34,z),(35,z if primary_lock_safe else p),(36,z if primary_pass else p),(38,challenge),(39,challenge if passed else p)]:
            res.append(record(g,arm,1,b,ids,H,V));render(b,ids,inv,ori,Path(inventory).parent,out/f'{g}_w{arm}')
        s[g].update(vote=vote,lock_pass=lock_safe,gate_pass=bool(passed),primary_gate_pass=bool(primary_pass))
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'gate.json').write_text(json.dumps(s,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
    for name,args in [('stage',['inventory','pred','ocr','initial','hyp','out','mapfile','exe']),('panel',['inventory','pred','ocr','initial','mapfile','choices','out','summary']),('choose',['inventory','pred','ocr','initial','mapfile','choices','audit','summary','out'])]:
        q=sub.add_parser(name)
        for k in args:q.add_argument(k)
    a=vars(p.parse_args());cmd=a.pop('cmd');globals()[cmd](**a)
