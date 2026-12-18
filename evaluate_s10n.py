"""Frozen C comparison, including separate top3 role selection ablations."""
import argparse,json,tempfile
from pathlib import Path
from evaluate_s10c import evaluate
def run(key,initial,previous,private,review,output):
    p=Path(private);prev=Path(previous);r=Path(review);read=lambda x:json.loads(Path(x).read_text())
    data=[x for x in read(initial) if x['group']=='C']+read(prev/'retained.json')+read(p/'full.json')+read(p/'retained.json')
    mp=read(p/'map.json')
    for a,num in [('elite',88),('archive',89)]:
        choices=read(r/a/'choices.json')['C']['ranking'];assert sorted(choices)==list('UVW')
        data.extend(dict(mp[a][lab],arm=num,rank=k+1) for k,lab in enumerate(choices))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'layouts.json';path.write_text(json.dumps(data));rows=evaluate(key,path)['layouts']
    out={};small=[]
    for a in sorted(set(x['arm'] for x in rows)):
        q=sorted([x for x in rows if x['arm']==a],key=lambda x:x['rank'])
        out[a]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),oracle_sheet=max(x['correct_sheet'] for x in q),top1=q[0])
        if a not in [80,81]:small.extend(q)
    meta=read(p/'scores.json')
    Path(output).write_text(json.dumps(dict(arms=out,layouts=small,budget={a:{k:m[k] for k in ['seed_count','pool_count','proposed','actual_new_ocr','locks']} for a,m in meta.items()}),indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in ['key','initial','previous','private','review','output']:a.add_argument(x)
    run(**vars(a.parse_args()))
