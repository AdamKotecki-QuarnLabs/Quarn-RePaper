import os,csv,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.distance import cdist
from collections import defaultdict
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.DictReader(open(p/'blind/inventory.csv')))
groups=defaultdict(list)
for r in rows:
 a=cv2.imread(str(p/'blind'/r['image']),0);m=cv2.imread(str(p/'blind'/r['mask']),0)
 a=((a<128)|(m<128)).astype(np.float32)
 # orientation from sharper baseline than top
 q=a[:,8:-8].sum(1)
 d=np.diff(gaussian_filter1d(q,1))
 d=d[5:-5]; d=d/(np.abs(d).max()+1e-8)
 score=(np.maximum(-d,0)**3).sum()-(np.maximum(d,0)**3).sum()
 ori=int(score<0)
 if ori:a=a[::-1,::-1].copy()
 r.update(a=a,ori=ori,orientation_score=score)
 groups[r['group']].append(r)
for g,rs in groups.items():
 grid=np.ones((int(np.ceil(len(rs)/6))*115,6*91),np.uint8)*255
 for j,r in enumerate(rs):
  a=cv2.resize(r['a'],(86,100)); y=j//6*115;x=j%6*91
  grid[y:y+100,x:x+86]=(255*(1-a)).astype(np.uint8)
  cv2.putText(grid,r['id'][:5]+('+' if r['ori'] else '-'),(x+2,y+112),0,.3,0,1)
 cv2.imwrite(str(p/f'orient{g}.png'),grid)
def write_csv(name, matrices, accepted={}):
 with open(p/name,'w') as f:
  w=csv.writer(f);w.writerow(['group','from_id','direction','to_id','rank','accepted'])
  for g,rs in groups.items():
   for d,M in matrices[g].items():
    for i,r in enumerate(rs):
     order=np.argsort(M[i])[:12]
     for k,j in enumerate(order):
      w.writerow([g,r['id'],d,rs[j]['id'],k+1,int((g,i,d,j) in accepted)])
bases={}
for g,rs in groups.items():
 sizes=np.array([r['a'].shape for r in rs])
 h=np.abs(sizes[:,0,None]-sizes[None,:,0]).astype(float);v=np.abs(sizes[:,1,None]-sizes[None,:,1]).astype(float)
 np.fill_diagonal(h,np.inf);np.fill_diagonal(v,np.inf)
 bases[g]=dict(RIGHT=h,LEFT=h,DOWN=v,UP=v)
write_csv('baseline.csv',bases)
# Reorient OCR preliminary results
ocr={r['id']:r for r in csv.DictReader(open(p/'ocr_orientation.csv'))}
for r in rows:
 if int(ocr[r['id']]['ori'])!=r['ori']:r['a']=r['a'][::-1,::-1].copy()
 r['ori']=int(ocr[r['id']]['ori'])
def interp(x,n):
 return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
def sm(x,s):return gaussian_filter1d(x,s)
def cmp(x,y):
 # alignment jitter at seam
 x=interp(x, max(len(x),len(y)));y=interp(y,len(x))
 den=max(12.,np.sum(x)+np.sum(y))
 ds=[]
 for sh in [-1,0,1]:
  yy=np.roll(y,sh);ds.append(np.sum(np.abs(x-yy))/den+.006*abs(sh))
 return min(ds),float((np.sum(x)+np.sum(y))/2)
def side(a,d,width=1):
 if d=='RIGHT':return a[:,-width:].mean(1)
 if d=='LEFT':return a[:,:width].mean(1)
 if d=='DOWN':return a[-width:,:].mean(0)
 return a[:width,:].mean(0)
def line(a):
 x=sm(a[:,4:-4].mean(1),5)
 return np.clip(x/.12,0,1)
def linecost(a,b):
 x,y=line(a),line(b);x=interp(x,max(len(x),len(y)));y=interp(y,len(x))
 return np.mean(np.abs(x-y))
def end_gap(a,b):
 # estimate baseline phase from row profile continuity via a 2-tile stack, period from autocorr independently
 x=line(a);y=line(b);q=np.r_[x,y]
 candidates=range(65,121)
 ac=np.array([np.sum(q[:-k]*q[k:])/max(1,np.linalg.norm(q[:-k])*np.linalg.norm(q[k:])) for k in candidates])
 k=list(candidates)[int(ac.argmax())]
 if ac.max()<0.45:return .2
 u=q[len(x)-k:len(x)];v=q[len(x):len(x)+k]
 return np.mean(np.abs(u-v))
hyp={}; raw={}; evid={}; combined={}
weights=[(1,.7,.2),(1,1.3,.15),(1,.35,.15),(1,.8,.0),(.8,1.8,.15),(1.2,.6,.1),(.9,.9,.4),(1,.5,.5),(1.3,1,.1),(.7,1.2,.3),(1,.8,.25),(1.1,.7,.05)]
for g,rs in groups.items():
 n=len(rs); mats={}; ev={}
 for d,opp in [('RIGHT','LEFT'),('DOWN','UP')]:
  seam=np.zeros((n,n));lineM=seam.copy(); blur=seam.copy();ink=seam.copy()
  for i,r in enumerate(rs):
   for j,s in enumerate(rs):
    if i==j:continue
    a,b=r['a'],s['a']
    v,w=side(a,d),side(b,opp)
    seam[i,j],ink[i,j]=cmp(v,w)
    blur[i,j]=cmp(sm(side(a,d,3),1),sm(side(b,opp,3),1))[0]
    lineM[i,j]=linecost(a,b) if d=='RIGHT' else end_gap(a,b)
  mats[d]=(seam,lineM,blur);ev[d]=ink
  mats[opp]=tuple(m.T for m in mats[d]);ev[opp]=ink.T
 raw[g]=mats;evid[g]=ev
 allhyp=[]
 for w0,w1,w2 in weights:
  mm={}
  for d,(s,l,b) in mats.items():
   # horizontal line phase is a strong constraint; vertical phase weaker than seam continuity
   M=w0*s+w1*l*(1.9 if d in ('RIGHT','LEFT') else .65)+w2*b
   np.fill_diagonal(M,np.inf);mm[d]=M
  allhyp.append(mm)
 hyp[g]=allhyp
 # choose balanced ensemble, use mean ranks for robust ranks + score
 combined[g]={}
 for d in mats:
  cs=np.stack([m[d] for m in allhyp]); rr=np.argsort(np.argsort(cs,axis=2),axis=2)
  M=np.mean(rr,axis=0)+.15*np.mean(cs,axis=0)
  np.fill_diagonal(M,np.inf)
  combined[g][d]=M
accepted=set()
for g,rs in groups.items():
 mm=combined[g]
 for d,opp in [('RIGHT','LEFT'),('DOWN','UP')]:
  M=mm[d]
  for i in range(len(rs)):
   oo=np.argsort(M[i]);j=oo[0];oo2=np.argsort(M[:,j])
   if oo2[0]!=i:continue
   # evaluate unanimous first across perturbations, seam signal support and score margin
   votes=sum(int(np.argmin(h[d][i])==j and np.argmin(h[opp][j])==i) for h in hyp[g])
   s,l,b=(m[i,j] for m in raw[g][d]); ink=evid[g][d][i,j]
   margin=min(M[i,oo[1]]-M[i,j],M[oo2[1],j]-M[i,j])
   if votes>=10 and ink>=9 and s<=.20 and margin>=.7 and (d=='DOWN' or l<.22):
    accepted.add((g,i,d,j));accepted.add((g,j,opp,i))
write_csv('predictions.csv',combined,accepted)
with open(p/'retained_top3.csv','w') as f:
 w=csv.writer(f);w.writerow(['group','hypothesis','from_id','direction','to_id','rank','score'])
 for g,rs in groups.items():
  for hi,m in enumerate(hyp[g]):
   for d,M in m.items():
    for i,r in enumerate(rs):
     for k,j in enumerate(np.argsort(M[i])[:3]):
      w.writerow([g,hi+1,r['id'],d,rs[j]['id'],k+1,M[i,j]])
print('accepted', {g:sum(x[0]==g for x in accepted) for g in groups})
