"""Diagnostic maps, explicitly placed using the key only after predictions."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from score_s09c2 import OUT,read,cut,edges
from match_s08i import reference
from freeze_s08i import index,verify
import zipfile,sys,json
from scipy.ndimage import binary_dilation
COLORS={'correct':'#68CEAF','wrong':'#FA8D70','abstain':'#C9D2DA','missing':'#293D50'}
def rgb(col):
    return tuple(bytes.fromhex(col.lstrip('#')))

def render(archive,work):
    verify(archive)
    labels=cut()
    lookup=read('c_key.csv')
    predicted=read('sorted.csv')
    mask=np.zeros(labels.shape,bool)
    mask[1:] |= labels[1:]!=labels[:-1]
    mask[:,1:] |= labels[:,1:]!=labels[:,:-1]
    mask=binary_dilation(mask,iterations=1)
    with zipfile.ZipFile(archive) as z:
        for doc,_,path in list(index(z,'D2'))[:3]:
            page=reference(z,path)
            lut=np.tile(np.array(rgb(COLORS['missing']),dtype=np.uint8),(labels.max()+1,1))
            for r,p in zip(lookup,predicted,strict=True):
                assert r['label']==p['label'] and r['doc']==p['doc']
                if doc!=r['doc']:continue
                state='abstain' if p['group']=='.' else 'correct' if p['correct']=='1' else 'wrong'
                lut[int(r['piece'])]=rgb(COLORS[state])
            maskrgb=lut[labels]
            annotated=maskrgb*(.62+.38*page[:,:,None]/255.)
            annotated[mask]=255
            Image.fromarray(annotated.astype('uint8')).resize((840,1100),Image.Resampling.LANCZOS).save(work/(doc+'.png'))
            Image.fromarray(page).resize((588,770),Image.Resampling.LANCZOS).save(work/(doc+'_source.png'))

if __name__=='__main__':render(*map(Path,sys.argv[1:]))
