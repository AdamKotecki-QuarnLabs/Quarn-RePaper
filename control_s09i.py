"""Measure contour controls at fixed geometry. No key access."""
from rank_s09i import OUT, np, sys, Path, images, profile, ranking, predict, signals
MODES=('base','contour','old_more','new_only','half','strong','minus40','minus10','plus10','plus40')

def shifted(imgs,y,valid):
    left,right=[np.stack([profile(im,r)[:3] for im in imgs]) for r in (False,True)]
    result=np.zeros((4,*valid.shape),'f')
    ii,jj=np.nonzero(valid)
    for k in range(0,len(ii),512):
        i,j=ii[k:k+512],jj[k:k+512]
        row=np.arange(512)[None,:]-y[i,j,None]
        a=right[i]
        for z,offset in enumerate((-40,-10,10,40)):
            b=left[j[:,None],:,(row+offset).clip(0,511)].transpose(0,2,1)
            mask=(a[:,0]>0)&(b[:,0]>0)&(left[j[:,None],0,row.clip(0,511)]>0)
            for index,w,p in ((1,.65,12.),(2,.35,32.)):
                u,v=a[:,index],b[:,index]
                result[z,i,j]+=2*w*np.sum(u*v*mask,axis=1)/(np.sum((u*u+v*v)*mask,axis=1)+p)
    return result

def run(folder,prev,work):
    with np.load(prev/'peaks.npz') as z:y,s=z['y'][:,:,0],z['s'][:,:,0]
    with np.load(work/'features.npz') as z:c=z['contour']
    imgs=images(folder)
    old=signals(imgs,y,s)[2]/.16
    bad=shifted(imgs,y,np.isfinite(s))
    for mode,delta in zip(MODES[2:],(.42*old,.58*c-.16*old,.21*c,.63*c,*(.42*bad)),strict=True):
        predict(ranking(s+delta),y,mode,work)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
