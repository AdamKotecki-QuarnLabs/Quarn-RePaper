"""Exploratory delayed pruning after initial beam pilot; key not used in generation."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
from beam_s10am import options,beam
from evaluate_s10al import verify
from paper_s09d import ranking

def run(out):
 verify(out,'matrix.sha256');t=time.monotonic();z=np.load(out/'matrix.npz');S,D,ids=z['S'],z['D'],list(z['ids']);rank=ranking(S[:,:,0]);opts=[options(S,D,rank,i,50) for i in range(len(rank))];visits=0;rows={}
 for i in range(len(rank)):
  ps,v=beam(i,opts,k=12);visits+=v;rows[f'{ids[i//2]}:{i%2}']=[dict(nodes=[f'{ids[j//2]}:{j%2}' for j in a],lags=list(b),score=round(c,8)) for a,b,c in ps[:3]]
 (out/'delayed.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');(out/'delayed.sha256').write_text(hashlib.sha256((out/'delayed.json').read_bytes()).hexdigest()+'  delayed.json\n');(out/'delayed_cost.json').write_text(json.dumps(dict(visits=visits,layouts=sum(map(len,rows.values())),elapsed=round(time.monotonic()-t,2)),indent=2)+'\n');print(visits,'elapsed',round(time.monotonic()-t,2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);run(p.parse_args().out)
