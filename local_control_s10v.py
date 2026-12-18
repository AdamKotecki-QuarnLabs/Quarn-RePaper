"""Model-free matched local control for the second seed; no renders needed."""
import argparse,json
from pathlib import Path
import numpy as np
from semantic_s10u import expand,select,decode,entry
def run(work):
 p=Path(work);d=p/'prediction';z=dict(np.load(d/'evidence.npz'));ids=z['ids'].tolist()
 parents=[decode(r,ids) for r in json.loads((d/'layouts.json').read_text()) if r['arm']==122]
 for rnd in range(2):
  rows,count=expand(parents,z);sel=select(rows);parents=[x[2] for x in sel]
  (p/f'local_r{rnd+1}.json').write_text(json.dumps(dict(budget=count,layouts=[entry(b,ids,s,131,i+1) for i,(_,_,b,s) in enumerate(sel)]),indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('work');q=p.parse_args();run(q.work)
