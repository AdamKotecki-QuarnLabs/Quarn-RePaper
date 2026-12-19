"""Reference-only SIFT registration diagnostic, no fragment ranking or labels."""
import json,sys
from pathlib import Path
import cv2,numpy as np
from evaluate_s10ax import sha

def calibrate(a,b):
    cv2.setRNGSeed(522);cv2.setNumThreads(2)
    s=cv2.SIFT_create(nfeatures=6000,contrastThreshold=.015)
    # For reconstruction restrict keypoints to visible yellow paper.
    mask=((b[:,:,1].astype(float)-b[:,:,0]>20)&(b[:,:,2].astype(float)-b[:,:,0]>20)).astype('uint8')*255
    mask=cv2.erode(mask,np.ones((3,3),np.uint8))
    ka,da=s.detectAndCompute(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),None)
    kb,db=s.detectAndCompute(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),mask)
    if da is None or db is None or len(db)<2:return {'keypoints':[len(ka),len(kb)],'matches':0,'groups':[]}
    matches=[m for pair in cv2.BFMatcher().knnMatch(da,db,k=2) if len(pair)==2 for m,n in [pair] if m.distance<.78*n.distance]
    X=np.float32([ka[m.queryIdx].pt for m in matches]);Y=np.float32([kb[m.trainIdx].pt for m in matches]);groups=[]
    initial=len(X)
    for _ in range(20):
        if len(X)<12:break
        M,flag=cv2.estimateAffinePartial2D(X,Y,method=cv2.RANSAC,ransacReprojThreshold=4,maxIters=10000)
        if M is None:break
        q=flag.ravel().astype(bool);n=int(q.sum());scale=float(np.linalg.norm(M[:,0]))
        if n>=12 and .40<=scale<=1.60:
            err=np.linalg.norm(X[q]@M[:,:2].T+M[:,2]-Y[q],axis=1)
            groups.append({'matrix':M.tolist(),'inliers':n,'scale':scale,'rotation_degrees':float(np.degrees(np.arctan2(M[1,0],M[0,0]))),'bbox':[X[q].min(0).tolist(),X[q].max(0).tolist()],'median_error_px':float(np.median(err))})
        X,Y=X[~q],Y[~q]
    return {'keypoints':[len(ka),len(kb)],'matches':initial,'groups':groups}

def main(ref,out):
    d={}
    for page in (6,7,8):
        a,b=[ref/f'page{page}-{i:03}.jpg' for i in (3,4)]
        d[str(page)]={'source_sha256':[sha(a),sha(b)],**calibrate(cv2.imread(str(a)),cv2.imread(str(b)))}
    out.write_text(json.dumps(d,indent=2)+'\n')
    print({p:[(g['inliers'],round(g['scale'],3),round(g['median_error_px'],2)) for g in x['groups']] for p,x in d.items()})
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
