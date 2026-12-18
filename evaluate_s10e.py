"""Evaluate S10e frozen candidate sets, feedback parents and independent verifier."""
import argparse,json,itertools
from pathlib import Path
from physical_s10a import load_key
from evaluate_s10c import evaluate

def run(key,initial,refined,split,feedback,feedback_map,verify,verify_map,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    data=sum([json.loads(Path(i).read_text()) for i in [initial,refined,split]],[])
    joined=out/'layouts.json';joined.write_text(json.dumps(data,indent=2))
    r=evaluate(key,joined)
    idx={(x['group'],x['arm'],x['rank']):x for x in r['layouts']}
    fb=json.loads(Path(feedback).read_text());fm=json.loads(Path(feedback_map).read_text())
    vm=json.loads(Path(verify_map).read_text());judge=json.loads(Path(verify).read_text())
    r['feedback_parent']={g:idx[g,3,fm[g].get(a['choice'],1)] for g,a in fb.items()}
    r['verification']={g:None if a['choice']=='NONE' else idx[(g,*vm[g][a['choice']])] for g,a in judge.items()}
    r['whole_accepted']={g:a.get('accept_whole',False) for g,a in judge.items()}
    return r
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['key','initial','refined','split','feedback','feedback_map','verify','verify_map','out']:p.add_argument(arg)
    a=p.parse_args();print(json.dumps(run(**vars(a)),indent=2))
