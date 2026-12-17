"""First lost stage of every known directed contact. Reference used only here."""
from replay_s09h import OUT,LAG,images,read,write,long_edge,profiles,curve,Path,np,sys
from score_s09c2 import physical
import hashlib
STAGES=('not_scored','outside','vertical','turn','side','budget','hit')
def verify(file,folder):
    for line in (OUT/file).read_text().splitlines():
        h,p=line.split()
        assert hashlib.sha256((folder/p).read_bytes()).hexdigest()==h,p
def ink(im,right):
    b,g,r,m=im.transpose(2,0,1)
    sheet=(m>0)&((g>=70)|(r<145))
    pos=96-sheet[:,::-1].argmax(1) if right else sheet.argmax(1)
    ix=(pos[:,None]+(-1 if right else 1)*np.arange(1,6)).clip(0,96)
    yy=np.arange(len(im))[:,None]
    return (sheet[yy,ix]&(r[yy,ix]<135)&(g[yy,ix]<125)).sum(1)>=2
def counts(a,b,t):
    v=np.arange(max(0,t),min(len(a),len(b)+t))
    valid=(long_edge(a,True)[8,v]>0)&(long_edge(b,False)[8,v-t]>0)
    left=ink(a,True)[v]&valid;right=ink(b,False)[v-t]&valid
    return int(valid.sum()),int(left.sum()),int(right.sum())
def group(a,b,threshold=5):
    return ('none','one','both')[int(a>=threshold)+int(b>=threshold)]
def stage(scored,allowed,aligned,turn,side,rank):
    if not scored:return 'not_scored'
    if not allowed:return 'outside'
    if not aligned:return 'vertical'
    if not turn:return 'turn'
    if not side:return 'side'
    if not rank:return 'budget'
    return 'hit'
def lookup(path):
    return {(int(r['src']),int(r['dst']),r['side'],int(r['turn'])):(int(r['rank']),int(r['side_rank'])) for r in read(path)}
def audit(folder,work):
    verify('pre.sha256',OUT.parents[1]);verify('blind.sha256',work)
    imgs=images(folder)
    with np.load(work/'peaks.npz') as z:x,y,s=z['x'],z['y'],z['s']
    results=[lookup(OUT.parent/p) for p in ['S09e/auto.csv','S09g/darpa_net.csv','S09g/darpa_mixed.csv']]
    sign,targets,xy=physical(read(OUT.parent/'S09c2/a_key.csv'))
    left,right=profiles(imgs)
    seq=[]
    for axis,a,b in sorted(targets):
        if axis!='X':continue
        u,v=(a-1)*2+sign[a],(b-1)*2+sign[b]
        ref=(xy[b][1]-xy[a][1])/.21
        overlap,il,ir=counts(imgs[u],imgs[v],round(ref))
        for i,j,back in [(u,v,0),(v^1,u^1,1)]:
            p,q=i//2+1,j//2+1
            r=ref+back*(len(imgs[v])-len(imgs[u]))
            key=(p,q,'RL'[i%2],i%2^j%2)
            (rank,side),(net,ns),(mix,ms)=[m.get(key,(0,0)) for m in results]
            scored=bool(np.isfinite(x[i,j]))
            near=(abs(.21*(LAG-r))<=6+1e-8)
            val,ln=curve(right[i],left[j:j+1])
            eligible=ln[0]>=154.5
            ok=eligible&near
            assert bool(eligible.any())==scored
            if scored:assert LAG[np.where(eligible,val[0],-np.inf).argmax()]==y[i,j,0]
            align=[abs(float(t)-r)*.21<=6+1e-8 and t!=999 for t in y[i,j]]
            best=next((k+1 for k,vv in enumerate(align) if vv),0)
            order=np.argsort(-x[i],kind='stable')
            full=list(order).index(j)+1 if scored else 0
            piece=1+len(set(order[:full-1]//2)-{j//2}) if scored else 0
            turn=bool(scored and x[i,j]>=x[i,j^1])
            assert bool(side)==bool(turn and 0<piece<=5)
            loss=stage(scored,ok.any(),align[0],turn,side,rank)
            diff=round(float(y[i,j,0]-r),3) if scored else None
            seq.append(dict(a=a,b=b,src=p,dst=q,side=key[2],turn=key[3],stage=loss,
                ink=group(il,ir),left_ink=il,right_ink=ir,reference_rows=overlap,
                max_rows_near=int(np.rint(ln[0,near].max())) if near.any() else 0,
                max_rows=int(np.rint(ln[0].max())),admissible=int(ok.any()),
                reference=round(r,3),guess=int(y[i,j,0]) if scored else '',error=diff if scored else '',
                alt2=int(y[i,j,1]) if y[i,j,1]!=999 else '',alt3=int(y[i,j,2]) if y[i,j,2]!=999 else '',
                nearest_peak=best,period_error=int(scored and not align[0] and abs(diff-round(diff/123)*123)<=6/.21 and round(diff/123)!=0),
                best_score=round(float(s[i,j,0]),6) if scored else '',
                best_near=round(float(val[0,ok].max()),6) if ok.any() else '',
                raw_rank=full,piece_rank=piece,turn_won=int(turn),side_rank=side,rank=rank,cnn=net,cnn_side=ns,mixed=mix))
    assert len(seq)==78
    write(OUT/'directions.csv',seq)
    pairs=[]
    for f,b in zip(seq[::2],seq[1::2]):
        assert f['src']==b['dst'] and f['dst']==b['src']
        pairs.append(dict(a=f['a'],b=f['b'],ink=f['ink'],left_ink=f['left_ink'],right_ink=f['right_ink'],
                       ref=f['reference'],lag=f['guess'],error=f['error'],peak=f['nearest_peak'],
                       forward=f['stage'],back=b['stage'],forward_rank=f['rank'],back_rank=b['rank'],
                       stage=max((f['stage'],b['stage']),key=STAGES.index)))
    write(OUT/'pairs.csv',pairs)
    stages=[]
    for unit,items in [('direction',seq),('pair',pairs)]:
        for threshold in (5,3,10):
            for g in ('all','both','one','none'):
                data=[r for r in items if g=='all' or group(r['left_ink'],r['right_ink'],threshold)==g]
                stages.append(dict(unit=unit,threshold=threshold,ink=g,n=len(data),**{s:sum(r['stage']==s for r in data) for s in STAGES}))
    write(OUT/'stages.csv',stages)
    sens=[]
    for tol in (3,6,9):
        for g in ('all','both','one','none'):
            sub=[r for r in seq if g=='all' or r['ink']==g]
            def good(r):return r['error']!='' and abs(r['error']*.21)<=tol+.0002
            sens.append(dict(tolerance=tol,ink=g,n=len(sub),aligned=sum(map(good,sub)),
                **{k:sum(good(r) and r[k]>0 for r in sub) for k in ('rank','side_rank','cnn','mixed')}))
    write(OUT/'sensitivity.csv',sens)

def identity():
    selected=[r for r in read(OUT.parent/'S09e/auto.csv') if int(r['rank'])]
    by={(r['src'],r['dst']):r for r in selected}
    assert len(selected)==len(by)==189*5
    decisions=[]
    for r in read(OUT/'directions.csv'):
        f=by.get((r['src'],r['dst']),{})
        decisions.append(dict(src=r['src'],dst=r['dst'],expected_side=r['side'],expected_turn=r['turn'],
            selected_rank=f.get('rank',0),selected_side=f.get('side',''),selected_turn=f.get('turn',''),
            correct_id=int(bool(f)),correct_side=int(f.get('side')==r['side']),
            correct_turn_and_side=int(f.get('side')==r['side'] and f.get('turn')==r['turn']),
            hit=int(r['stage']=='hit')))
    write(OUT/'identity.csv',decisions)

if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
    identity()
