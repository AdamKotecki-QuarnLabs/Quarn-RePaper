"""Check the packed PNG, display order, input and original tiles in the original viewer."""
import json,sys,base64
from pathlib import Path
import cv2 as cv
import numpy as np
from gaps_s08l import digest

def run(html,folder):
    html=Path(html);folder=Path(folder)
    s=html.read_text()
    rows=json.loads(s.split('const data=')[1].split(', el=id=>')[0])
    buf=base64.b64decode(s.split('data:image/png;base64,')[1].split("'")[0])
    atlas=cv.imdecode(np.frombuffer(buf,np.uint8),1)
    count=0
    for f in sorted(folder.glob('D2_D???.npz')):
        z=dict(np.load(f));r=dict(np.load(f.with_suffix('.ref.npz')));a=dict(np.load(f.with_suffix('.pred.npz')))
        tags=z['T'].astype('u1')
        for bit,m in enumerate(['linear','direct','diffusion'],1):
            tags|=((a[m]>=.5).astype('u1')<<bit)
        for j in np.flatnonzero(r['ok']):
            pos,x,y=map(int,z['C'][j])
            assert rows[count][:6]==[f.stem.split('_')[1],j,pos,x,y,int(z['T'][j].sum())]
            v,u=divmod(count,80)
            tile=atlas[v*32:v*32+32,u*32:u*32+32]
            assert np.array_equal(tile[:,:,0],tags[j])
            assert np.array_equal(tile[:,:,1],r['Y'][j])
            assert np.array_equal(tile[:,:,2],z['X'][j])
            count+=1
    assert count==len(rows)==5755
    print(digest(html),count,'identical pairs')

if __name__=='__main__':
    run(*sys.argv[1:])
