"""Pack a self-contained, offline viewer of the S09 raster maps."""
from pathlib import Path
import numpy as np
from PIL import Image
import io,base64,json,sys
def encode(im):
    b=io.BytesIO()
    im.save(b,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def build(folder,out):
    d={}
    for name in ['darpa','d2','cross38','micro12']:
        root=folder/(name+'_damage')/'private'
        m=np.load(root/'owners.npy')
        s=np.asarray(Image.open(root/'status.png'))
        assert m.max()<65536 and m.shape==(3300,2520)
        d[name]=encode(Image.fromarray(np.stack((m%256,m//256,s*100),axis=2).astype('uint8')))
    d['sample']=encode(Image.open(root/'source.png').convert('L'))
    page=Path(__file__).with_name('viewer_s09.html').read_text()
    out.write_text(page.replace('/*DATA*/null',json.dumps(d)))
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
