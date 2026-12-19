"""Private reference diagnostic. Fits provided source/target correspondences only."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import cv2
from pairing_static_s10bb11 import read_exact
from prepare_s10bb11 import arr
from transfer_s10bb11 import mask_contour
def fit(src,dst,similarity=False):
    # x,y row convention, output OpenCV 2x3 mapping src -> dst.
    sc=src.mean(0);dc=dst.mean(0);a=src-sc;b=dst-dc
    u,s,vt=np.linalg.svd(a.T@b)
    d=np.eye(2);d[1,1]=np.sign(np.linalg.det(u@vt));r=u@d@vt
    den=np.sum(a*a)
    if den<=1e-12:raise ValueError('degenerate correspondence set')
    scale=float(np.sum(s*np.diag(d))/den) if similarity else 1.
    if scale<=0:raise ValueError('nonpositive scale')
    t=dc-sc@r*scale
    return np.column_stack((scale*r.T,t)),scale
def split(source_idx):
    order=np.argsort(source_idx,kind='stable');test=np.zeros(len(order),bool)
    test[order[(np.arange(len(order))//10)%5==0]]=True
    return ~test,test
def strict_split(source_idx,target_idx):
    values=np.unique(target_idx)
    selected=values[(np.arange(len(values))//10)%5==0]
    test=np.isin(target_idx,selected)
    train=(~test)&(~np.isin(source_idx,source_idx[test]))
    assert not set(source_idx[train])&set(source_idx[test])
    assert not set(target_idx[train])&set(target_idx[test])
    return train,test
def residual(T,a,b):return np.linalg.norm(a@T[:,:2].T+T[:,2]-b,axis=1)
def collision(T,scale,source,target):
    # Maps target fragment into source fragment frame. Outside-frame areas contribute no intersection.
    warped=cv2.warpAffine(target.astype(np.uint8),T,(source.shape[1],source.shape[0]),flags=cv2.INTER_NEAREST)>0
    denominator=min(source.sum(),target.sum()*scale**2)
    if denominator<=0:raise ValueError('empty mask')
    return float((source&warped).sum()/denominator)
def audit(raw,strict=False):
    d=read_exact(raw);rows=[];masks=[mask_contour(arr(im),arr(c)) for im,c in zip(d['img_all'],d['full_pcd_all'])]
    for k,(i,j) in enumerate(d['GT_pairs']):
        ii=arr(d['source_ind'][k]);jj=arr(d['target_ind'][k])
        a=arr(d['full_pcd_all'][j])[jj][:,::-1].astype(float)
        b=arr(d['full_pcd_all'][i])[ii][:,::-1].astype(float)
        train,test=strict_split(ii,jj) if strict else split(ii)
        row={'pair_ordinal':k,'fit_count':int(train.sum()),'test_count':int(test.sum()),'unique_source_indices':int(len(np.unique(ii))),'unique_target_indices':int(len(np.unique(jj))),'train_test_source_overlap':int(len(set(ii[train])&set(ii[test]))),'train_test_target_overlap':int(len(set(jj[train])&set(jj[test])))}
        for name,sim in [('rigid',False),('similarity',True)]:
            try:
                if train.sum()<3 or test.sum()<3:raise ValueError('insufficient disjoint observations')
                T,s=fit(a[train],b[train],sim)
            except ValueError as exc:
                row[name]={'invalid':str(exc),'diagnostic_pass':False};continue
            r=residual(T,a[test],b[test])
            c=collision(T,s,masks[i],masks[j])
            row[name]={'scale':s,'train_median':float(np.median(residual(T,a[train],b[train]))),'test_median':float(np.median(r)),'test_p90':float(np.quantile(r,.9)),'collision':c,'diagnostic_pass':bool(np.median(r)<=3 and np.quantile(r,.9)<=8 and c<=.02)}
        rows.append(row)
    summary={}
    for name in ('rigid','similarity'):
        rr=[r[name] for r in rows if 'invalid' not in r[name]]
        summary[name]={k:np.quantile([r[k] for r in rr],[0,.25,.5,.75,1]).tolist() for k in ('scale','train_median','test_median','test_p90','collision')}
        summary[name].update(valid=len(rr),invalid=len(rows)-len(rr),passes=sum(r['diagnostic_pass'] for r in rr),residual_pass=sum(r['test_median']<=3 and r['test_p90']<=8 for r in rr),collision_pass=sum(r['collision']<=.02 for r in rr))
    return {'source_sha256':hashlib.sha256(Path(raw).read_bytes()).hexdigest(),'strict_disjoint_indices':strict,'pairs':len(rows),'fit_count':sum(r['fit_count'] for r in rows),'test_count':sum(r['test_count'] for r in rows),'summary':summary,'rows':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('out',type=Path);p.add_argument('--strict',action='store_true');a=p.parse_args()
    a.out.write_text(json.dumps(audit(a.raw,a.strict),indent=2)+'\n')
