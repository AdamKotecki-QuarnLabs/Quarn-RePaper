"""Fresh-corpus matched A0/A2 replicate; seed fixed independently of truth."""
import argparse,json,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from signed_s10q import duplicate
from feedback_s10e import read,matrices,valid
from local_s10f import tile_images
from bands_s10t import cues
from global_s10h import record

def load_evidence(w):
 inv=[r for r in read(w/'blind/inventory.csv') if r['group']=='C'];ids=[r['id'] for r in inv];n=len(ids)
 H,V=matrices(ids,[r for r in read(w/'predictions.csv') if r['group']=='C'])
 ori={r['id']:int(r['ori']) for r in read(w/'ocr_orientation.csv')}
 tiles=tile_images(inv,ori,w/'blind');D=duplicate([tiles[i] for i in range(n)]);R=np.zeros((n+1,n+1));R[:n,:n]=np.clip((D-.65)/.35,0,1)
 F,P,reliable=cues(tiles,n);return dict(ids=ids,H=H,V=V,R=R,F=F,P=P,duplicate=D,reliable=reliable)
def run(work,exe,steps=20000):
 w=Path(work).resolve();z=load_evidence(w);ids=z['ids'];n=len(ids)
 def job(q):
  seed,arm=q;o=w/f'seed{seed}';pred=o/'prediction';pred.mkdir(parents=True,exist_ok=True)
  inp=pred/f'arm{arm}.in';states=pred/f'arm{arm}.states'
  with inp.open('w') as f:
   f.write(f'{n} {seed} {steps} {arm}\n')
   for k in ('H','V','R','F','P'):np.savetxt(f,z[k],fmt='%.8f')
  subprocess.run([str(Path(exe).resolve()),str(inp),str(states)],check=True)
  rows=[]
  for line in states.read_text().splitlines():
   kind,r,k,v,g,a,bor,band,score,*xs=line.split()
   if kind=='beam' and int(r)==2:
    b=np.array(xs,int).reshape(2,6,6);valid(b,n);r=record('C',120+arm,int(k),b,ids,z['H'],z['V']);r.update(score=float(score));rows.append(r)
  return seed,arm,rows
 jobs=[(s,a) for s in (61921,61922) for a in (0,2)]
 with ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(job,jobs))
 for seed in (61921,61922):
  o=w/f'seed{seed}';pred=o/'prediction';np.savez_compressed(pred/'evidence.npz',**z)
  (pred/'layouts.json').write_text(json.dumps([r for s,a,ls in res if s==seed for r in ls],indent=2))
  for f in ('blind','ocr_orientation.csv'):
   (o/f).symlink_to(w/f,target_is_directory=f=='blind')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('work');p.add_argument('exe');p.add_argument('--steps',type=int,default=20000);q=p.parse_args();run(**vars(q))
