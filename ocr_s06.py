"""Read local S05 seams. Save only numerical evidence, no text or scans."""
import os
os.environ["OMP_THREAD_LIMIT"] = "1"
import ctypes as ct
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from features_s04 import CAL, SPAN, SIZE, ROOT, digest, profiles, offsets, layout
from scores_s05 import shuffle_ids
from solve_s05 import solve

DIC = Path("/usr/share/hunspell/en_US.dic")
ENG = Path("/usr/share/tesseract-ocr/5/tessdata/eng.traineddata")
WIDTH = 80
PAD = 12


class Reader:
    def __init__(self):
        api = ct.CDLL("libtesseract.so.5")
        ptr, num, string = ct.c_void_p,ct.c_int,ct.c_char_p
        def bind(name, result, *args):
            f = getattr(api,"Tess"+name)
            f.restype, f.argtypes = result, args
            return f
        self.ctx = bind("BaseAPICreate",ptr)()
        if bind("BaseAPIInit3",num,ptr,string,string)(self.ctx,os.fsencode(ENG.parent),b"eng"):
            raise RuntimeError("Cannot load OCR")
        bind("BaseAPISetPageSegMode",None,ptr,num)(self.ctx,6)
        self.image = bind("BaseAPISetImage",None,ptr,ptr,num,num,num,num)
        self.dpi = bind("BaseAPISetSourceResolution",None,ptr,num)
        self.tsv = bind("BaseAPIGetTsvText",ptr,ptr,num)
        self.release = bind("DeleteText",None,ptr)
        self.clear = bind("BaseAPIClear",None,ptr)
        self.delete = bind("BaseAPIDelete",None,ptr)

    def read(self, tile):
        a = np.ascontiguousarray(tile,dtype=np.uint8)
        h,w = a.shape
        self.image(self.ctx,a.ctypes.data,w,h,1,w)
        self.dpi(self.ctx,300)
        p = self.tsv(self.ctx,0)
        if not p:
            raise RuntimeError("Tesseract returned null")
        try:
            return ct.string_at(p).decode("utf-8")
        finally:
            self.release(p)
            self.clear(self.ctx)


def lexicon(path):
    terms = set()
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        word = line.split("/")[0].lower()
        if not re.fullmatch("[a-z]+",word):
            continue
        for size in range(4,min(8,len(word))+1):
            terms.update(word[i:i+size] for i in range(len(word)-size+1))
    return terms


def signals(tsv,terms,seam=PAD+WIDTH):
    ocr, lang = [], []
    for line in tsv.splitlines():
        p = line.split("\t",11)
        if len(p)!=12 or p[0]!="5":
            continue
        x,w = int(p[6]),int(p[8])
        conf = float(p[10])
        word = p[11].strip().lower()
        if x>seam-4 or x+w<seam+4 or sum(z.isalnum() for z in word)<2 or conf<0:
            continue
        ocr.append(max(-1,min(1,(conf-50)/50)))
        if re.fullmatch("[a-z]{4,}",word):
            start = max(0,(len(word)-8)//2)
            lang.append(0.5 if word[start:start+8] in terms else -0.5)
    return [len(ocr),sum(ocr)/max(1,len(ocr)),len(lang),sum(lang)/max(1,len(lang))]


def bands(mask,gray):
    # Same row origin and four-pixel grouping as S04. Straighten the two
    # boundaries independently. Whiten points outside the current strip.
    left = mask.argmax(1)
    right = mask.shape[1]-1-mask[:,::-1].argmax(1)
    good = np.flatnonzero((right-left>=24)&mask.any(1))
    y = np.arange(good[0]+100,good[-1]-99)
    y = y[:len(y)//4*4]
    def side(x,delta):
        cols = np.interp(y,good,x[good]).astype(int)[:,None]+delta
        ok = (cols>=0)&(cols<mask.shape[1])
        idx = y[:,None],np.clip(cols,0,mask.shape[1]-1)
        return np.where(ok & (mask[idx]>0),gray[idx],255).astype(np.uint8)
    return np.stack([side(left,np.arange(1,WIDTH+1)),side(right,np.arange(-WIDTH,0))])


def page_tiles(z,keys,group,page):
    edges, imgs = [], []
    for key in sorted(keys):
        mask = np.load(io.BytesIO(z.read(key)),allow_pickle=False)
        photo = key.replace("/masks/","/strips/")[:-4]+(".jpeg" if group=="D2" else ".jpg")
        with Image.open(io.BytesIO(z.read(photo))) as im:
            gray = np.asarray(im.convert("L"))
        edges.append(profiles(mask,gray)[:,0])
        imgs.append(bands(mask,gray))
        if imgs[-1].shape[1]!=4*edges[-1].shape[1]:
            raise ValueError("S04 row mismatch")
    length = min(e.shape[1] for e in edges)
    delta = offsets(np.stack([e[:,:CAL] for e in edges]))
    room = length-CAL-np.ptp(delta)
    if room<SPAN:
        raise ValueError("Invalid origin")
    starts = CAL+(room-SPAN)//2+delta-delta.min()
    region = np.stack([a[:,4*s:4*(s+SPAN)] for a,s in zip(imgs,starts)])
    grid = layout(np.broadcast_to(np.arange(SPAN),(len(keys),2,SPAN)),SIZE,"staggered")[0]
    tile = np.stack([np.stack([a[:,4*r[0]:4*(r[-1]+1)] for r in indices[0]]) for a,indices in zip(region,grid)])
    ids = shuffle_ids(group,page,len(keys)*4)
    return tile.reshape(-1,2,SIZE*4,WIDTH)[ids]


def patch(tiles,d,i,j):
    h = SIZE*2
    left = tiles[i,1,d*h:(d+1)*h]
    right = tiles[j,0,(1-d)*h:(2-d)*h]
    return np.pad(np.hstack([left,right]),PAD,constant_values=255)


def setup(archive):
    global z,reader,terms
    z = zipfile.ZipFile(archive)
    reader = Reader()
    terms = lexicon(DIC)


def process(args):
    group,page,keys,path,dest = args
    s = np.load(path,allow_pickle=False)
    geo = solve(s,30)["geo"]
    tiles = page_tiles(z,keys,group,page)
    if len(tiles)!=geo.shape[1]:
        raise ValueError("Incorrect page")
    records = []
    for d,i in zip(*np.where(geo>=0)):
        j = geo[d,i]
        a = patch(tiles,d,i,j)
        records.append([d,i,j,*signals(reader.read(a),terms)])
    out = Path(dest)/(path.stem+".npy")
    np.save(out,np.asarray(records,dtype=float).reshape(-1,7),allow_pickle=False)
    return path.stem,len(records)


def run(archive,scores,dest,workers="6"):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Archive mismatch")
    if digest(DIC)!="829a043cf078d1e80e886289a13823454977f442a239a859d2133ea61944aa60" or digest(ENG)!="7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2":
        raise ValueError("Language file mismatch")
    Path(dest).mkdir(exist_ok=True,parents=True)
    jobs = []
    with zipfile.ZipFile(archive) as a:
        keys = {}
        for name in a.namelist():
            if "/mechanical/" in name and "/masks/" in name and name.endswith(".npy"):
                fields = name.split("/")
                keys.setdefault((fields[1],fields[3]),[]).append(name)
        for path in sorted(Path(scores).glob("D[23]_D*.npy")):
            g,p = path.stem.split("_")
            jobs.append((g,p,keys[g,p],path,dest))
    with ProcessPoolExecutor(int(workers),initializer=setup,initargs=(archive,)) as pool:
        for i,r in enumerate(pool.map(process,jobs),1):
            if i%10==0 or i==len(jobs):
                print(i,r,flush=True)


if __name__=="__main__":
    run(*sys.argv[1:])
