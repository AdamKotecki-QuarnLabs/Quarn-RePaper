"""Create display copies of frozen mosaics and paired references."""
from pathlib import Path
import json, zipfile
from concurrent.futures import ProcessPoolExecutor
from match_s08i import reference, index, verify, digest
from PIL import Image
folder=Path('../plates8i');folder.mkdir(exist_ok=True)
freeze=Path('../freeze8i')
rows=json.loads((freeze/'frozen.json').read_text())
def convert(job):
 g,doc,ref,r=job
 with zipfile.ZipFile('../archive8i.zip') as z:
  assert digest(freeze/r['image'])==r['sha256']
  a=reference(z,ref)
  for tag,im in [('ref',Image.fromarray(a)),('rec',Image.open(freeze/r['image']))]:
   im.thumbnail((1400,1740),Image.Resampling.LANCZOS)
   im.save(folder/f'{g}_{doc}_{tag}.jpg',quality=84,optimize=True)
if __name__=="__main__":
 verify("../archive8i.zip")
 jobs=[]

 with zipfile.ZipFile('../archive8i.zip') as z:
  for g in ['D2','D3']:
   for doc,keys,ref in index(z,g):
    r=rows[len(jobs)]
    assert (r['group'],r['doc'])==(g,doc)
    jobs.append((g,doc,ref,r))
 with ProcessPoolExecutor(5) as pool:list(pool.map(convert,jobs))
