"""Balanced chain-level clustering before reconstruction of C."""
import argparse,json,subprocess,io,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pathlib import Path
import numpy as np
from collections import defaultdict
from scipy.linalg import eigh
from sklearn.feature_extraction.text import TfidfVectorizer
from feedback_s10e import matrices,render,read,split_probe
from local_s10f import tile_images

def chains(ids,pred):
    # High-confidence reciprocal horizontal paths, with no cycle and length <= 6.
    accepted={(r['from_id'],r['direction'],r['to_id']) for r in pred if r['accepted']=='1'}
    cand=sorted((r['from_id'],r['to_id']) for r in pred if r['accepted']=='1' and r['direction']=='RIGHT' and (r['to_id'],'LEFT',r['from_id']) in accepted)
    comps=[[i] for i in ids];owner={i:k for k,i in enumerate(ids)}
    for a,b in cand:
        x,y=owner[a],owner[b]
        if x==y or comps[x][-1]!=a or comps[y][0]!=b or len(comps[x])+len(comps[y])>6:continue
        comps[x]+=comps[y]
        for i in comps[y]:owner[i]=x
        comps[y]=[]
    return [c for c in comps if c]

def partition(ids,H,V,txt,comps,stitched=None):
    n=len(ids);ix={i:k for k,i in enumerate(ids)};m=len(comps)
    graph=H[:n,:n]+H[:n,:n].T+V[:n,:n]+V[:n,:n].T
    keep=np.zeros_like(graph,dtype=bool)
    for i in range(n):keep[i,np.argsort(graph[i])[-8:]]=True
    graph=np.where(keep|keep.T,graph,0)
    gg=np.zeros((m,m))
    for a,ca in enumerate(comps):
        for b,cb in enumerate(comps):
            if a!=b:gg[a,b]=graph[np.ix_([ix[i] for i in ca],[ix[i] for i in cb])].sum()/np.sqrt(len(ca)*len(cb))
    try:
        # Sequence of available recognized text within each intact chain.
        x=TfidfVectorizer(analyzer='char',ngram_range=(3,5),min_df=2).fit_transform([(stitched or {}).get(tuple(c)) or ' '.join(txt[i] for i in c) for c in comps])
        sim=(x@x.T).toarray();np.fill_diagonal(sim,0)
    except ValueError:sim=np.zeros_like(gg)
    a=gg/max(gg.max(),1)+0.4*sim
    _,v=eigh(np.diag(a.sum(axis=1))-a);f=v[:,1]
    # Balanced knapsack, maximize weighted Fiedler separation without splitting a chain.
    dp={0:(0.,())}
    for i,c in enumerate(comps):
        for k,(s,chosen) in list(dp.items()):
            w=k+len(c)
            if w<=n//2:
                val=s+float(f[i])*len(c)
                if w not in dp or val>dp[w][0]:dp[w]=(val,chosen+(i,))
    if n//2 not in dp:return None
    sel=set(dp[n//2][1])
    return [[x for j,c in enumerate(comps) if (j in sel)==flag for x in c] for flag in (True,False)]

def run(inventory,pred,ocr,out,exe,steps=20000,rounds=2):
    out=Path(out);out.mkdir(exist_ok=False,parents=True)
    inv=[r for r in read(inventory) if r['group']=='C'];ids=[r['id'] for r in inv];ix={i:k for k,i in enumerate(ids)}
    oc=read(ocr);ori={r['id']:int(r['ori']) for r in oc};txt={r['id']:r['text'+r['ori']] for r in oc}
    pp=[r for r in read(pred) if r['group']=='C'];H,V=matrices(ids,pp);cc=chains(ids,pp)
    # OCR the actual joined multi-tile strips, keeping language tokens in reading order.
    tiles=tile_images(inv,ori,Path(inventory).parent)
    def ocr_chain(c):
        if len(c)==1:return tuple(c),txt[c[0]]
        im=Image.new('RGB',(180*len(c),240),'white')
        for j,i in enumerate(c):im.paste(tiles[ix[i]],(j*180,0))
        buf=io.BytesIO();im.save(buf,format='PNG')
        ret=subprocess.run(['tesseract','stdin','stdout','--psm','6'],input=buf.getvalue(),capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
        return tuple(c),ret.stdout.decode(errors='replace').strip()
    with ThreadPoolExecutor(max_workers=4) as ex:stitched=dict(ex.map(ocr_chain,cc))
    cluster=partition(ids,H,V,txt,cc,stitched)
    (out/'stitched_ocr.json').write_text(json.dumps([{'ids':list(c),'text':t}for c,t in stitched.items()],ensure_ascii=False,indent=2))
    control=split_probe(ids,H,V,txt);res=[]
    for arm,clusters in [(10,control),(11,cluster)]:
        if clusters is None:continue
        boards=[];total=0
        for p,cl in enumerate(clusters):
            ii=[ix[i] for i in cl]+[len(ids)];sub=[m[np.ix_(ii,ii)] for m in (H,V)];n=len(cl)
            inp=out/f'{arm}_{p}.in';states=out/f'{arm}_{p}.states'
            with inp.open('w') as f:
                f.write(f'{n} 1 {steps} {rounds} {7103+p}\n')
                for m in sub:np.savetxt(f,m,fmt='%.8f')
            subprocess.run([str(Path(exe).resolve()),str(inp),str(states),str(out/f'{arm}_{p}.log.csv')],check=True)
            l=next(x for x in states.read_text().splitlines() if x.startswith('3 1 '));_,_,obj,*flat=l.split();total+=float(obj)
            boards.append(np.array([len(ids) if int(i)==n else ix[cl[int(i)]] for i in flat]).reshape(6,6))
        b=np.array(boards);render(b,ids,inv,ori,Path(inventory).parent,out/f'C_w{arm}')
        res.append(dict(group='C',arm=arm,rank=1,objective=total,boards=[[[None if i==len(ids) else ids[i] for i in row]for row in page]for page in b]))
    (out/'layouts.json').write_text(json.dumps(res,indent=2));(out/'chains.json').write_text(json.dumps(dict(chains=cc,control=control,chain_partition=cluster),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['inventory','pred','ocr','out','exe']:p.add_argument(k)
    a=p.parse_args();run(**vars(a))
