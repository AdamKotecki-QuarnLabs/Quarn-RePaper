"""Cross-axis cycle corroboration on frozen physically shredded DARPA edges."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from context_s09e import images
from short_s10z import key as short_key
from loop_s10x import reference,assess

def load_short(path):
    out={}
    for r in csv.DictReader(open(path)):
        if r['side'] not in 'BT':continue
        i,j=short_key(r);out.setdefault(i,[]).append((j,int(r['side_rank'])))
    return {i:sorted(v,key=lambda a:a[1]) for i,v in out.items()}

def metric(imgs):
    h=[len(im) for im in imgs]
    d=[float(np.median(len(im)-1-(im[::-1,19:78,3]>0).argmax(0))+.5) for im in imgs]
    return h,d

def lookup(e):
    return {i:{j:(lag,rank) for j,lag,score,rank in rows} for i,rows in e.items()}

def bottom(a,b,l,short,long,h,d):
    best=0.;which=None
    for c,rc in short.get(a,[]):
        C=c^1
        if C//2 in (a//2,b//2):continue
        yc=d[a]+d[c]-h[c]
        for q,rq in short.get(b,[]):
            D=q^1
            if len({a//2,b//2,C//2,D//2})!=4:continue
            cd=long.get(C,{}).get(D)
            if cd is None:continue
            t,rr=cd
            residual=abs(l+d[b]+d[q]-h[q]-yc-t)
            if residual>=32:continue
            v=(1-residual/32)/math.sqrt(rc*rq*rr)
            if v>best:best=v;which=[C,D,float(residual),rc,rq,rr]
    return best,which

def support(a,b,l,short,long,h,d):
    v,c=bottom(a,b,l,short,long,h,d)
    u,k=bottom(b^1,a^1,l+h[b]-h[a],short,long,h,d)
    return round(v+u,8),c,k

def predict(e,short,h,d):
    long=lookup(e);out={}
    for a,rows in e.items():
        out[str(a)]=[]
        for b,l,s,r in rows:
            v,c,k=support(a,b,l,short,long,h,d)
            out[str(a)].append(dict(dst=b,lag=l,score=s,rank=r,support=v,below=c,above=k))
    return out

def permute(short,h,rng):
    order=np.arange(len(h)//2)
    for group in np.array_split(np.argsort(np.asarray(h)[::2],kind='stable'),10):
        order[group]=rng.permutation(group)
    p=(2*order[:,None]+np.arange(2)).ravel()
    out={int(p[i]):[(int(p[j]),r) for j,r in v] for i,v in short.items()}
    return out

def rankrows(rows,w):
    return sorted(rows,key=lambda a:(-(a['score']+w*a['support']),a['rank']))

def evaluate(p,ref,w):
    out=dict(roots=len(p),known_roots=len(ref),supported=sum(any(x['support']>0 for x in v) for v in p.values()),
             proposals_supported=sum(x['support']>0 for v in p.values() for x in v),first=0,top3=0,first_directions=0,top3_directions=0,gained=0,lost=0)
    detail=[]
    for i,rr in ref.items():
        v=p.get(str(i),[]);ranked=rankrows(v,w)
        def hits(opts):return {j for j,(k,y) in enumerate(rr) if any(x['dst']==k and abs(x['lag']-y)*.21<=6.0002 for x in opts)}
        a=hits(v[:1]);b=hits(ranked[:1]);c=hits(ranked[:3])
        out['first']+=bool(b);out['top3']+=bool(c);out['first_directions']+=len(b);out['top3_directions']+=len(c)
        out['gained']+=bool(b) and not a;out['lost']+=bool(a) and not b
        detail.append(dict(root=i,base=int(bool(a)),first=int(bool(b)),top3=int(bool(c)),
                          candidate=ranked[0]['dst'] if ranked else -1,rank=ranked[0]['rank'] if ranked else 0))
    return out,detail

def families(f,p,ref,w):
    out=dict(first=0,top3=0,styki=0,oracle_styki=0)
    for i,r in ref.items():
        v=f.get(str(i),[]);s={x['dst']:x['support'] for x in p.get(str(i),[])}
        opt=sorted(v,key=lambda c:-(c['score']+w*s.get(c['ids'][1],0)))[:3]
        a=[assess(c,ref) for c in opt]
        out['first']+=a[0][0] if a else 0;out['top3']+=max((x[0] for x in a),default=0)
        out['styki']+=sum(a[0]) if a else 0;out['oracle_styki']+=max(map(sum,a),default=0)
    return out

def write(p,x):
    p.write_text(json.dumps(x,indent=2)+'\n')

def main(repo,source,out):
    out.mkdir(exist_ok=True,parents=True)
    for n in ('frozen.sha256','family.sha256'):
        for line in (source/n).read_text().splitlines():
            h,f=line.split();assert hashlib.sha256((source/f).read_bytes()).hexdigest()==h,f
    e={int(i):v for i,v in json.loads((source/'edges.json').read_text()).items()}
    f=json.loads((source/'family.json').read_text());h,d=metric(images(repo/'workL2'))
    sh=load_short(repo/'docs/S09e/color.csv')
    predictions={'physical':predict(e,sh,h,d),'context_control':predict(e,load_short(repo/'docs/S09e/auto.csv'),h,d)}
    rng=np.random.default_rng(2026121807)
    for i in range(20):predictions[f'null{i:02d}']=predict(e,permute(sh,h,rng),h,d)
    write(out/'predictions.json',predictions);write(out/'geometry.json',{'h':h,'d':d})
    (out/'frozen.sha256').write_text(''.join(hashlib.sha256((out/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in ('predictions.json','geometry.json')))
    ref=reference(repo/'docs/S09h/directions.csv')
    result={};detail=[]
    for name,p in predictions.items():
        result[name]={}
        for w in (0,1,2):
            s,r=evaluate(p,ref,w);s['family']=families(f,p,ref,w);result[name][str(w)]=s
            detail.extend(dict(arm=name,weight=w,**x) for x in r)
    write(out/'results.json',result)
    with (out/'details.csv').open('w',newline='') as fp:
        ww=csv.DictWriter(fp,fieldnames=detail[0]);ww.writeheader();ww.writerows(detail)
    for n in ('physical','context_control'):print(n,result[n])
    for w in ('1','2'):
        print('null',w,[(result[k][w]['first'],result[k][w]['top3']) for k in result if k.startswith('null')])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('repo',type=Path);a.add_argument('source',type=Path);a.add_argument('out',type=Path);p=a.parse_args();main(p.repo,p.source,p.out)
