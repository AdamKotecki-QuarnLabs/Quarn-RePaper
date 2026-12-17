"""Rank by alignment quality alone, and test the same network away from the seam."""
import numpy as np
from pathlib import Path
import sys
from rank_s09g import strips,bank,OUT,list5,write,neural,take
def main(folder,work,weights):
    imgs=bank(strips(folder/'test.png'))
    with np.load(OUT/'blind.npz') as z:t=z['lines_lag']
    with np.load(work/'evidence.npz') as z:line=z['line']
    write(OUT/'interior.csv',list5(take(line,t),t))
    inside=[im.copy() for im in imgs]
    for v,u in zip(inside,imgs):
        v[:,:10]=u[:,8:18];v[:,-10:]=u[:,-18:-8]
    write(OUT/'inset.csv',list5(neural(inside,t,weights),t))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
