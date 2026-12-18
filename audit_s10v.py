"""Score frozen replication prediction files; no key use in generation."""
import argparse,json
from pathlib import Path
from evaluate_s10c import evaluate
from audit_s10u import audit
def run(root,keys):
 p=Path(root);k=Path(keys);out={}
 for b in ('V1','V2'):
  d=p/b;key=k/b/'PRIVATE_key.csv';r={}
  for seed in (61921,61922):
   path=d/f'seed{seed}/prediction/layouts.json';ls=evaluate(key,path)['layouts']
   r[str(seed)]={}
   for arm in (120,122):
    a=[x for x in ls if x['arm']==arm]
    r[str(seed)][str(arm)]={'rank1':a[0],'oracle':{f:max(x[f] for x in a) for f in ('correct_pairs','exact_positions','correct_sheet')}}
  for rnd in (1,2):
   path=d/f'seed61922/local_r{rnd}.json';q=d/f'tmp_local_r{rnd}.json';q.write_text(json.dumps(json.loads(path.read_text())['layouts']));ls=evaluate(key,q)['layouts'];q.unlink();r[f'second_seed_local_r{rnd}']={'rank1':ls[0],'oracle':{f:max(x[f] for x in ls) for f in ('correct_pairs','exact_positions','correct_sheet')}}
  r['semantic']=audit(key,d/'semantic',d/'seed61921/prediction/layouts.json');out[b]=r
 return out
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('root');a.add_argument('keys');q=a.parse_args();print(json.dumps(run(**vars(q)),indent=2))
