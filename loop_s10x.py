"""Local three-piece chain search on frozen DARPA S09i hypotheses."""
import argparse,csv,hashlib,json,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from context_s09e import images

def load_edges(path):
    out={}
    for r in csv.DictReader(open(path)):
        if r['side'] not in 'RL': continue
        i=2*(int(r['src'])-1)+int(r['side']=='L')
        j=2*(int(r['dst'])-1)+(i%2^int(r['turn']))
        out.setdefault(i,[]).append((j,int(r['lag']),float(r['score']),int(r['side_rank'])))
    return {i:sorted(v,key=lambda e:e[3]) for i,v in out.items()}

def candidates(edges,i,limit=5):
    rows=[]
    for j,l,s,_ in edges.get(i,[])[:limit]:
        for k,m,t,_ in edges.get(j,[])[:limit]:
            if len({i//2,j//2,k//2})==3:
                rows.append(dict(ids=[i,j,k],lags=[l,m],score=round(s+t,6)))
    return sorted(rows,key=lambda a:(-a['score'],a['ids']))

def mutate(pool,parent):
    pp=parent['ids']
    return [parent]+[r for r in pool if sum(a!=b for a,b in zip(pp,r['ids']))==1][:2]

def render_row(imgs,case):
    ids=case['ids']; l,m=case['lags']; ys=[0,l,l+m]; start=min(ys); end=max(y+len(imgs[i]) for i,y in zip(ids,ys))
    c=Image.new('RGB',(3*97,end-start),(235,235,235))
    for k,(i,y) in enumerate(zip(ids,ys)):
        a=imgs[i][:,:,[2,1,0,3]].copy()
        im=Image.fromarray(a,'RGBA'); c.paste(im,(97*k,y-start),im)
    return c

def panel(imgs,options,path):
    ims=[render_row(imgs,r) for r in options]
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    h=max(i.height for i in ims)
    # Native resolution, side-by-side, no synthesized pixels.
    canvas=Image.new('RGB',(len(ims)*315,h+48),'white');d=ImageDraw.Draw(canvas)
    for k,im in enumerate(ims):
        d.text((k*315+10,7),chr(65+k),fill='black',font=f)
        canvas.paste(im,(k*315+9,36))
    canvas.save(path)

def blind(cases,imgs,folder,seed):
    folder.mkdir(exist_ok=True,parents=True); mapping={}
    for n,opts in cases.items():
        opts=list(opts);random.Random(seed+int(n)).shuffle(opts)
        panel(imgs,opts,folder/f'{n}.png');mapping[n]={chr(65+i):r for i,r in enumerate(opts)}
    return mapping

def write(path,obj):
    path.write_text(json.dumps(obj,indent=2)+'\n')

def select(mapping,choices):
    return {n:mapping[n][choices[n]['choice']] if choices[n]['choice'] in mapping[n] else max(mapping[n].values(),key=lambda x:x['score']) for n in mapping}

def reference(path):
    out={}
    for r in csv.DictReader(open(path)):
        i=2*(int(r['src'])-1)+int(r['side']=='L')
        j=2*(int(r['dst'])-1)+(i%2^int(r['turn']))
        out.setdefault(i,[]).append((j,float(r['reference'])))
    return out

def assess(chain,ref):
    a,b,c=chain['ids'];l,m=chain['lags']
    def hit(i,j,lag):return int(any(k==j and abs(y-lag)*.21<=6.0002 for k,y in ref.get(i,[])))
    return [hit(a,b,l),hit(b,c,m)]

def aggregate(allp,ref,e):
    out=dict(roots_total=378,roots_with_candidates=len(allp),known_roots=len(ref),
             known_directions=sum(map(len,ref.values())))
    out['direct_top5_first']=sum(any(any(j==k and abs(l-y)*.21<=6.0002 for k,y in ref[i])
                                      for j,l,s,b in e.get(i,[])) for i in ref)
    for name in ('r1_top1','r1_oracle','full_pool_oracle','r2_control_top1','r2_control_oracle'):
        total=0
        for i in ref:
            p=allp.get(str(i),{})
            if not p.get('r1'): continue
            opts=([p['r1'][0]] if name=='r1_top1' else p['r1'] if name=='r1_oracle'
                  else p['pool'] if name=='full_pool_oracle' else mutate(p['pool'],p['r1'][0]))
            total+=(assess(max(opts,key=lambda x:x['score']),ref)[0] if name.endswith('top1')
                    else max(assess(x,ref)[0] for x in opts))
        out[name]=total
    return out

def main(action,repo,work,folder,choice=None):
    e=load_edges(repo/'docs/S09i/joint.csv')
    if action=='generate':
        allp={str(i):dict(r1=candidates(e,i,3)[:3],pool=candidates(e,i,5)) for i in sorted(e)}
        write(work/'all.json',allp)
        (work/'all.sha256').write_text(hashlib.sha256((work/'all.json').read_bytes()).hexdigest()+'  all.json\n')
        ref=reference(repo/'docs/S09h/directions.csv')
        ids=random.Random(101812).sample(sorted(ref),12)
        cases={f'{n+1:02d}':allp[str(i)] for n,i in enumerate(ids)}
        write(work/'cases.json',cases)
        write(work/'r1.json',blind({n:r['r1'] for n,r in cases.items()},images(repo/'workL2'),folder,33))
    elif action=='aggregate':
        allp=json.loads((work/'all.json').read_text());ref=reference(repo/'docs/S09h/directions.csv')
        write(work/'all_roots.json',aggregate(allp,ref,e))
    elif action=='mutate':
        cases=json.loads((work/'cases.json').read_text());m=json.loads((work/'r1.json').read_text());ch=json.loads(choice.read_text())
        selected=select(m,ch)
        control={n:mutate(r['pool'],r['r1'][0]) for n,r in cases.items()}
        agent={n:mutate(r['pool'],selected[n]) for n,r in cases.items()}
        write(work/'control.json',control)
        write(work/'r2.json',blind(agent,images(repo/'workL2'),folder,67))
    else:
        cases=json.loads((work/'cases.json').read_text());ref=reference(repo/'docs/S09h/directions.csv')
        m1=json.loads((work/'r1.json').read_text());m2=json.loads((work/'r2.json').read_text());c=json.loads((work/'control.json').read_text())
        ch1=json.loads((work/'choice1.json').read_text());ch2=json.loads(choice.read_text())
        s1=select(m1,ch1);s2=select(m2,ch2)
        rows=[]
        for n,r in cases.items():
            variants={'r1_geo':r['r1'][0],'r1_agent':s1[n],'r2_geo':max(c[n],key=lambda x:x['score']), 'r2_agent_geo':max(m2[n].values(),key=lambda x:x['score']),'r2_agent':s2[n]}
            row={'case':n}
            for k,v in variants.items():row[k]=assess(v,ref)
            for k,v in [('r1',r['r1']),('r2_control',c[n]),('r2_agent_pool',list(m2[n].values()))]:
                row[k+'_oracle']=max((assess(x,ref) for x in v),key=lambda q:(sum(q),q[0]))
            row['r1_choice']=ch1[n]['choice'];row['r2_choice']=ch2[n]['choice'];rows.append(row)
        write(work/'results.json',rows)
        print({k:[sum(r[k][i] for r in rows) for i in (0,1)] for k in rows[0] if isinstance(rows[0][k],list)})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action');p.add_argument('repo',type=Path);p.add_argument('work',type=Path);p.add_argument('folder',type=Path);p.add_argument('--choice',type=Path);a=p.parse_args();main(a.action,a.repo,a.work,a.folder,a.choice)
