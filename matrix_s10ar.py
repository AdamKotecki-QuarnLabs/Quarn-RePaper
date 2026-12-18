"""Parallel, resumable execution of the frozen S10an score for P4.
FFT lengths, profile extraction, lag coordinates and numpy expressions retained.
The only changes are scheduling, parameters explicitly predeclared for P4, and checkpointing.
"""
import argparse,csv,hashlib,time,json,concurrent.futures
from pathlib import Path
import cv2,numpy as np
from scipy import fft
from PIL import Image
import search_s10an as s

def prepare(folder):
    global LEN,RIGHT,GROUPS,SPECTRA
    s.MIN_ROWS,s.SEP,s.MARGIN=37,7,4
    ids=[];imgs=[];cv2.setNumThreads(1)
    for r in csv.DictReader((folder/'pieces.csv').open()):
        if int(r['review']):continue
        f=folder/'pieces'/f"{r['id']}.png"
        assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
        a=np.asarray(Image.open(f));ids.append(r['id']);imgs.extend((a,a[::-1,::-1].copy()))
    LEN=np.array([len(v) for v in imgs]);L=[s.profiles(v,False) for v in imgs];RIGHT=[s.profiles(v,True) for v in imgs]
    GROUPS=[g for g in (np.where(LEN<=256)[0],np.where(LEN>256)[0]) if len(g)]
    SPECTRA={}
    for i,inds in enumerate(GROUPS):
        w=int(LEN[inds].max())
        for h in set(256 if x<=256 else int(LEN.max()) for x in LEN):
            nfft=fft.next_fast_len(h+w-1);a=np.zeros((len(inds),9,nfft),'f')
            for k,j in enumerate(inds):a[k,:,:LEN[j]]=L[j]
            SPECTRA[i,nfft]=fft.rfft(a,axis=-1)
    return ids

def row(i):
    n=len(LEN);S=np.full((n,5),-np.inf,'f');D=np.zeros((n,5),'i2')
    for gidx,inds in enumerate(GROUPS):
        h=256 if LEN[i]<=256 else int(LEN.max());w=int(LEN[inds].max());nfft=fft.next_fast_len(h+w-1)
        l=SPECTRA[gidx,nfft];r=fft.rfft(RIGHT[i],n=nfft);lags=np.arange(-w+s.MIN_ROWS,h-s.MIN_ROWS+1)
        if not len(lags):continue
        def conv(a,b):return fft.irfft(a*b.conj(),n=nfft)[:,:,lags]
        xy=conv(r[:4],l[:,:4]);aa=conv(r[4:8],l[:,8:9]);bb=conv(r[8:9],l[:,4:8]);ln=conv(r[8:9],l[:,8:9])[:,0];norm=(aa+bb).clip(0);sim=(2*xy/(norm+np.array([3.,3.,1.,18.])[None,:,None])).transpose(1,0,2);compat=sim[:2]-.27*((norm[:,:2]-2*xy[:,:2])/(norm[:,:2]+4)).transpose(1,0,2);total=compat[0]+.28*compat[1]+.34*sim[2]+.16*sim[3];valid=(ln>=s.MIN_ROWS)&(inds[:,None]//2!=i//2);z=np.where(valid,total,-np.inf);S[inds,:3],D[inds,:3]=s.peaks(z,lags)
        for p,f in ((3,2),(4,3)):
            q=np.where(valid,sim[f],-np.inf);S[inds,p]=q.max(1);D[inds,p]=lags[q.argmax(1)]
    return i,S,D

def generate(folder,out,workers=4):
    import multiprocessing as mp
    start=time.monotonic();out.mkdir(exist_ok=True,parents=True);ids=prepare(folder);n=len(LEN)
    manifest={'ids':ids,'csv':hashlib.sha256((folder/'pieces.csv').read_bytes()).hexdigest(),'code':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    mf=out/'checkpoint.json';resume=mf.exists()
    if resume:assert json.loads(mf.read_text())==manifest
    mode='r+' if resume else 'w+'
    S=np.lib.format.open_memmap(out/'S.npy',mode=mode,dtype='f',shape=(n,n,5))
    D=np.lib.format.open_memmap(out/'D.npy',mode=mode,dtype='i2',shape=(n,n,5))
    done=np.lib.format.open_memmap(out/'done.npy',mode=mode,dtype='bool',shape=(n,))
    if not resume:done[:]=False;done.flush();mf.write_text(json.dumps(manifest)+'\n')
    todo=np.flatnonzero(~done).tolist();print('resume',n-len(todo),'of',n,'workers',workers,flush=True)
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('fork')) as pool:
        for i,a,b in pool.map(row,todo,chunksize=4):
            S[i]=a;D[i]=b;S.flush();D.flush();done[i]=True;done.flush()
            if i%100==0:print('rank',i,round(time.monotonic()-start,1),flush=True)
    assert done.all()
    np.savez_compressed(out/'matrix.npz',ids=np.array(ids),S=S,D=D)
    (out/'matrix.sha256').write_text(hashlib.sha256((out/'matrix.npz').read_bytes()).hexdigest()+'  matrix.npz\n')
    print('elapsed',time.monotonic()-start,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);p.add_argument('--workers',type=int,default=4);a=p.parse_args();generate(a.folder,a.out,a.workers)
