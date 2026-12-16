"""Diagnostic only. Locate D049 printed content on the original without edge scores."""
import csv
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from PIL import Image
from scipy.signal import correlate
from features_s04 import ROOT,digest


def ink(a):
    return np.maximum(210.-np.asarray(a,dtype=float),0.)/210.


def match(a,b):
    # Normalized correlation at every possible origin of b inside a.
    h,w = b.shape
    x = b-b.mean()
    def sums(arr):
        z = np.pad(arr.cumsum(0).cumsum(1),((1,0),(1,0)))
        return z[h:,w:]+z[:-h,:-w]-z[:-h,w:]-z[h:,:-w]
    power = sums(a*a)-sums(a)**2/b.size
    den = np.sqrt(np.maximum(power,0)*np.sum(x*x))
    cc = correlate(a,x,mode="valid",method="fft")
    score = np.divide(cc,den,out=np.zeros_like(cc),where=den>1e-5)
    y,i = np.unravel_index(score.argmax(),score.shape)
    return float(score[y,i]),int(i),int(y)


def audit(z,upper=106):
    mapping = json.loads(z.read("datasets/D3/mechanical/doc2image.json"))
    with Image.open(z.open("datasets/"+mapping["D049"])) as im:
        src = im.convert("L")
    for idx in range(18,23):
        path = "datasets/D3/mechanical/D049/"
        with Image.open(z.open(path+f"strips/D049{idx}.jpg")) as im:
            strip = np.array(im.convert("L"))
        mask = np.load(io.BytesIO(z.read(path+f"masks/D049{idx}.npy")),allow_pickle=False)
        for band in range(4):
            lo = 100+band*780
            hi = lo+780
            interior = np.flatnonzero(mask[lo:hi].all(axis=0))
            l,r = interior[0]+5,interior[-1]-4
            if r-l<20 or not mask[lo:hi,l:r].all():
                raise ValueError("No common interior")
            patch = Image.fromarray(strip[lo:hi,l:r])
            top = max(0,lo-290)
            area = src.crop((0,top,src.width,min(hi+290,src.height)))
            a = ink(area.resize((area.width//3,area.height//3),Image.Resampling.BOX))
            candidates = []
            for scale in np.arange(90,upper+1,2):
                size = tuple(round(v*scale/300) for v in patch.size)
                b = ink(patch.resize(size,Image.Resampling.BOX))
                score,x,y = match(a,b)
                candidates.append((score,round((x+size[0]/2)*area.width/a.shape[1]),
                                   round(y*area.height/a.shape[0]+top),int(scale)))
            score,x,y,scale = max(candidates)
            yield dict(strip=idx,band=band+1,source_x=x,source_y=y,scale_pct=scale,
                       correlation=round(score,4))


def run(archive,dest):
    if digest(archive)!=json.loads((ROOT/"S01c/results.json").read_text())["sha256"]:
        raise ValueError("Wrong archive")
    with zipfile.ZipFile(archive) as z:
        rows = [dict(upper=upper,**r) for upper in (106,114) for r in audit(z,upper)]
    with (Path(dest)/"D049.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    run(*sys.argv[1:])
