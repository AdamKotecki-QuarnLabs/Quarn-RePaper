"""Reopen the frozen rankings only after comparing their digest with the commitment."""
from prepare_s09d import OUT,write,read,Path,np,hashlib,sys,gzip,json
from score_s09c import confidence,threshold,ci,folds
import csv
MODES={'center1':([0],1),'center5':([0],5),'pair1':([1],1),'pair5':([1],5),
       'local1':([2],1),'local5':([2],5),'pair_search':([1,3,4],5)}

def decide(s,cols,k,positive):
    sub=s[cols,:k,:]
    valid=np.isfinite(sub).all((0,2))
    if not valid[0]:return -1,0.,0.,len(sub[0,0])+1,0
    z=sub[:,valid].mean(axis=1,dtype=float).max(0)
    pred,score=confidence(z)
    _,absent=confidence(np.delete(z,positive))
    return pred,float(score),float(absent),int((z>=z[positive]).sum()),int(valid.sum())

def calibrate(rows,fold):
    vals=np.array(rows)
    score,missing,right=vals[:,1],vals[:,2],vals[:,3]==1
    cuts=np.zeros(len(rows))
    for k in range(5):
        train=fold!=k
        cuts[~train]=threshold(score[train],right[train],missing[train])
    return score>=cuts,missing>=cuts,cuts

def run(work,legacy):
    p=work/'run/scores.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(OUT/'predictions.sha256').read_text().split()[0]
    with np.load(p) as z:s,n,delta,cc=(z[k] for k in ['scores','counts','dy','cc'])
    meta=read(work/'key.csv')
    old=np.load(legacy/'D3_truth.npy')-np.r_[0,n.cumsum()[:-1]]
    docs=np.array([r['doc'] for r in meta]);fold=folds(docs)
    assert len(set(docs))==86 and len(meta)==len(n)==1045 and n.sum()==23171
    key=[];candidates=[]
    for r,count,k in zip(meta,n,old,strict=True):
        ids=list(map(int,r['right_ids'].split()))
        assert sorted(ids+[int(r['source'])])==list(range(1,count+2))
        t=list(map(int,r['old_slots'].split())).index(k)
        assert ids[t]==int(r['old_target'])==int(r['source'])+1
        key.append(t);candidates.append(ids)
    splits=np.split(s,n.cumsum()[:-1],axis=2)
    truth=np.array(key)+np.r_[0,n.cumsum()[:-1]]
    metrics=[];rows=[];cuts=[];signals={};changes=[]
    def stats(name,rank,accept,missing,count):
        good=rank==1;signals[name]=good.astype(int)
        num=int(accept.sum());hit=int((accept&good).sum())
        metrics.append(dict(mode=name,n=len(rank),first=int(good.sum()),top5=int((rank<=5).sum()),
            accepted=num,correct=hit,wrong=num-hit,hidden=int(missing.sum()),no_center=int((count==0).sum()),
            incomplete=int((count< (1 if name.endswith('1') else 5)).sum())))
    prior=read(OUT.parent/'S09c/decisions.csv')
    for name,tag in [('old1','one'),('old5','five')]:
        prev=[r for r in prior if r['shift']=='0' and r['mode']==tag]
        assert all((r['doc'],r['pos'],r['y'],int(q))==(t['doc'],t['pos'],t['y'],int(t['key'])) for r,t,q in zip(meta,prev,old,strict=True))
        stats(name,*[np.array([int(t[k]) for t in prev],dtype=typ) for k,typ in [('rank',int),('accepted',bool),('false_absent',bool),('windows',int)]])
    for mode,(cols,length) in MODES.items():
        answers=[decide(sub,cols,length,t) for sub,t in zip(splits,key,strict=True)]
        accept,missing,cut=calibrate(answers,fold)
        rank,count=np.array(answers,dtype=float)[:,3:].T
        stats(mode,rank,accept,missing,count)
        for k in range(5):cuts.append(dict(mode=mode,fold=k,threshold=cut[fold==k][0]))
        for i,(pred,score,alt,rr,windows) in enumerate(answers):
            r=meta[i];d=delta[truth[i],min(cols)]
            if mode=='pair_search' and windows:
                tmp=splits[i][cols]
                mask=np.isfinite(tmp).all((0,2))
                d+=(0,-3,3)[int(tmp[:,mask,key[i]].mean(1,dtype=float).argmax())]
            rows.append(dict(mode=mode,doc=r['doc'],pos=r['pos'],y=r['y'],source=r['source'],target=r['old_target'],
                         pred=candidates[i][pred] if pred!=-1 else 0,rank=rr,windows=windows,dy_target=int(d),
                         score=round(score,7),hidden_score=round(alt,7),fold=int(fold[i]),accepted=int(accept[i]),
                         hidden=int(missing[i]),choices=n[i]))
    for a,b in [('pair5','pair1'),('pair5','old5'),('local5','local1'),('local5','pair5'),('pair_search','pair5'),('center5','center1')]:
        v=signals[a]-signals[b]
        changes.append(dict(mode=a,versus=b,won=int((v>0).sum()),lost=int((v<0).sum()),**ci(docs,v)))
    write(OUT/'metrics.csv',metrics);write(OUT/'changes.csv',changes);write(OUT/'thresholds.csv',cuts)
    write(OUT/'decisions.csv',rows)
    print(*(str(list(m.values())) for m in metrics),sep='\n');print(*changes,sep='\n')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
