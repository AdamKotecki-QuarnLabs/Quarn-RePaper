"""Post-score checks against the separate left/right context registrations from S08l.1."""
import cv2 as cv
from prepare_s09d import *
from context_s08l1 import jobs,panel
from score_s09c import write
import csv
def check(work,oldwork):
    with gzip.open(OUT.parent/'S08l1/D3_audit.csv.gz','rt') as f:
        loc={(r['doc'],int(r['seam']),int(r['y'])+16):r for r in csv.DictReader(f)}
    with gzip.open(OUT.parent/'S08i/frozen.json.gz') as f:
        geo={r['doc']:r for r in json.load(f) if r['group']=='D3'}
    if not (OUT/'metrics.csv').is_file():raise RuntimeError('Score first')
    raw=read(work/'key.csv');old=read(OUT.parent/'S09c/decisions.csv')
    old5=[r for r in old if r['mode']=='five' and r['shift']=='0']
    decisions=read(OUT/'decisions.csv')
    results=[]
    for mode in ('center5','pair5','local5','pair_search'):
        new=[r for r in decisions if r['mode']==mode]
        for j,(r,q,b) in enumerate(zip(raw,new,old5,strict=True)):
            d=r['doc'];pos=int(r['pos']);y=int(r['y'])
            a=loc[d,pos,y]
            assert a['left_ok']==a['right_ok']=='True'
            assert abs(int(a['left_y'])-int(a['right_y']))<=2
            # Reconstruct integer vertical offsets from the original affine transforms.
            def shift(k):
                g=geo[d]['geometry'][k];tr=g['affine']
                # cx maps to start+width/2 under rotation about (cx,h/2).
                cx=(g['start']+g['width']/2-tr[0][2]-tr[0][1]*3356/2)/tr[0][0]
                base=-tr[1][0]*cx+(1-tr[1][1])*3356/2
                return round(tr[1][2]-base)
            assert shift(pos-1)==y-int(r['raw_y'])
            prev=shift(pos-1)-shift(pos)
            target=prev+int(a['left_y'])-int(a['right_y'])
            results.append(dict(doc=d,pos=pos,y=y,mode=mode,usable=int(a['usable']),source=r['source'],
                target=r['old_target'],pred=q['pred'],rank=int(q['rank']),accepted=int(q['accepted']),
                old_rank=int(b['rank']),expected=target,prev=prev,applied=int(q['dy_target']),
                residual=int(q['dy_target'])-target,left_dx=a['left_x'],left_dy=a['left_y'],right_dx=a['right_x'],right_dy=a['right_y']))
    write(OUT/'audit.csv',results)
    for mode in ('center5','pair5','local5','pair_search'):
        w=[v for v in results if v['mode']==mode]
        for g in (w,[v for v in w if v['usable']]):
            print(mode,len(g),sum(abs(v['residual'])<=2 for v in g),sum(v['rank']==1 for v in g),sum(v['rank']<=5 for v in g))
    # Compare every source measurement with S09b; this check is separate from ranking.
    from rank_s09d import window
    blocks=[]
    for p in sorted((work/'anonymous').glob('*.npz')):
        with np.load(p) as data:
            profiles=data['profiles']
            blocks.extend(profiles[i,1,:,y+128-250:y+128+251] for i,y in zip(data['left'],data['centers']))
    with np.load(oldwork/'D3.npz') as data:
        a=data['a']
    v=window(np.stack(blocks),0)
    print('source control',a.shape,np.array_equal(a,v),np.max(abs(a-v)),np.sum(np.any(a!=v,axis=(1,2))))
    changed=np.any(a!=v,axis=(1,2))
    fractional=np.array([geo[r['doc']]['geometry'][int(r['pos'])-1]['start']%1 for r in raw])
    assert np.all(fractional[changed]==.5)
    np.testing.assert_array_equal(a[fractional==0],v[fractional==0])

def render(archive,raw,folder,work):
    meta=read(work/'key.csv');scores=np.load(work/'run/scores.npz')
    shifts=np.split(scores['dy'],scores['counts'].cumsum()[:-1])
    for doc in ('D053','D077'):
        record=next(r for r in read(OUT/'audit.csv') if r['mode']=='pair5' and r['doc']==doc and int(r['pos'])==(1 if doc=='D053' else 7))
        y=int(record['y']);p=int(record['pos'])
        j=next(i for i,r in enumerate(meta) if r['doc']==doc and int(r['pos'])==p)
        row=meta[j];height=int(row['raw_y']);order=list(map(int,row['right_ids'].split()))
        job=next(j for j in jobs(archive,raw,folder) if j[3]['group']=='D3' and j[3]['doc']==doc)
        aligned=panel(*job[:-1])[2];keys=job[5]
        with gzip.open(OUT.parent/'S08l1/D3_audit.csv.gz','rt') as f:
            a=next(r for r in csv.DictReader(f) if r['doc']==doc and int(r['seam'])==p and int(r['y'])+16==y)
        x=int(a['x'])+16
        def piece(z,idx,right,center):
            m,img=readstrip(z,keys[idx-1])
            _,_,_,base=strip(m,img)
            l=m.argmax(1);r=m.shape[1]-1-m[:,::-1].argmax(1)
            rows=np.flatnonzero(m.any(1)&(r-l>=24))[100:-100]
            slope,bias=np.polyfit(rows,(l[rows]+r[rows])/2,1)
            w=float(np.median(r[rows]-l[rows]+1))
            cx=bias+slope*len(m)/2
            tr=cv.getRotationMatrix2D((cx,len(m)/2),-float(np.degrees(np.arctan(slope))),1.)
            tr[:,2]+=[140+w/2-cx,147-center]
            warp=lambda q:cv.warpAffine(q,tr,(int(w)+280,295),flags=cv.INTER_NEAREST)
            mask=warp(m.astype('uint8'));pic=warp(img)
            ed=round(float(np.median(mask.argmax(1) if right else mask.shape[1]-1-mask[:,::-1].argmax(1))))
            sl=slice(ed-9,ed+71) if right else slice(ed-70,ed+10)
            return np.where(mask[:,sl],pic[:,sl],194)
        with zipfile.ZipFile(archive) as z:
            anchor=piece(z,int(row['source']),False,height)
            imgs=[]
            for idx in ([18,3] if doc=='D053' else [12,8]):
                dy=shifts[j][order.index(idx),1]
                imgs.append(np.hstack([anchor,np.full((295,2),90,np.uint8),piece(z,idx,True,height+dy)]))
        for side in ['left','right']:
            u=x+int(a[side+'_x']);v=y+int(a[side+'_y'])
            imgs.append(aligned[v-147:v+148,u-81:u+81])
        for k,img in enumerate(imgs):
            assert img.shape==(295,162)
            cv.imwrite(str(work/f'{doc}_{k}.png'),img)
        cv.imwrite(str(work/f'{doc}.png'),np.hstack(imgs))
if __name__=='__main__':globals()[sys.argv[1]](*map(Path,sys.argv[2:]))
