"""Recompute at every pitch that appeared in an unlabeled half-sample."""
from pathlib import Path
import numpy as np
from collections import Counter
import sys,csv
from context_s09e import images,rows,OUT,apply,write
from color_s09e import match
from guard_s09e import guard
from null_s09e import pack

def main(folder,work):
    with open(OUT/'periods.csv') as f:
        freq=Counter(float(r['pitch']) for r in csv.DictReader(f) if r['sample'].startswith('half'))
    imgs=images(folder)
    with np.load(work/'matrix.npz') as data:
        x,t,y,d,h=[data[k] for k in ('x','lag','y','d','h')]
    old=rows(x,t,y);results=[]
    for pitch in sorted(freq):
        fresh=match(imgs,pitch)
        ctx,_=apply(x,t,fresh,d,h)
        out=guard(old,rows(x,t,ctx))
        results.append(pack(out,len(h)//2))
    np.savez_compressed(OUT/'sensitivity.npz',pitches=sorted(freq),counts=[freq[p] for p in sorted(freq)],lists=results)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
