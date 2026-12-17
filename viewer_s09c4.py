"""Offline inspection of the frozen PNG rankings and comparison with the withheld key."""
from pathlib import Path
from score_s09c4 import table,OUT
import json,sys,io,base64
from PIL import Image
from trial_s09c3 import pages
import numpy as np

def uri(im):
    stream=io.BytesIO()
    im.save(stream,'PNG',optimize=False,compress_level=3)
    return 'data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
def build(folder,dest,pdf):
    pieces=[None]
    refs=table(OUT/'../S09c3/key.csv')
    for j,r in enumerate(refs,1):
        with Image.open(folder/'plates'/f'{j:04d}.png') as im:
            pieces.append([uri(im),int(r['doc'][1:]),int(r['flip']),int(r['x']),int(r['y']),int(r['w']),int(r['h']),[],[]])
    for p in table(folder/'alt/plates_details.csv'):
        pieces[int(p['id'])][7].append([int(p['target']),p['side'],int(p['turn'])])
    for p in table(folder/'alt/plates.csv'):
        pieces[int(p['id'])][8].append([int(p['candidate']),p['side'],int(p['turn']),float(p['dx']),float(p['dy']),int(p['rank']),int(p['last']),int(p['side_rank']),int(p['side_last'])])
    # Key-based reference, displayed separately and never used by the search.
    orig=[uri(Image.fromarray(a)) for a in pages(pdf)]
    raw=Path(__file__).with_name('viewer_s09c4.html').read_text()
    dest.write_text(raw.replace('/*PIECES*/',json.dumps(pieces,separators=(',',':'))).replace('/*SOURCE*/',json.dumps(orig)))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
