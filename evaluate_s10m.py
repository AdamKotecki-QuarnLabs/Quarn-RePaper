"""Evaluate frozen C baseline, recombination generation/retention and blind rankings."""
import argparse,json,tempfile
from pathlib import Path
from evaluate_s10c import evaluate
def run(key,initial,previous,private,control,review,output):
    p=Path(private);prev=Path(previous);read=lambda x:json.loads(Path(x).read_text())
    data=[x for x in read(initial) if x['group']=='C']+read(prev/'retained.json')+read(p/'full.json')+read(p/'retained.json')
    for mp,ch,arm in [(read(prev/'map.json')['diverse'],read(Path(control)/'choices.json'),73),(read(p/'map.json'),read(Path(review)/'choices.json'),74)]:
        labs=ch['C']['ranking'];assert sorted(labs)==list('UVW')
        data.extend(dict(mp[lab],arm=arm,rank=k+1) for k,lab in enumerate(labs))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'layouts.json';path.write_text(json.dumps(data));rows=evaluate(key,path)['layouts']
    out={};small=[]
    for a in sorted(set(x['arm'] for x in rows)):
        q=sorted([x for x in rows if x['arm']==a],key=lambda x:x['rank'])
        out[a]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),oracle_sheet=max(x['correct_sheet'] for x in q),top1=q[0])
        if a!=70:small.extend(q)
    # Joint improvement, not independently maximized position or edge metrics.
    g=[x for x in rows if x['arm']==70]
    seed=[x for x in rows if x['arm']==64]
    base_max=[max(x[k] for x in seed) for k in ['correct_pairs','exact_positions','correct_sheet']]
    jointly=[x for x in g if all(x[k]>=v for k,v in zip(['correct_pairs','exact_positions','correct_sheet'],base_max))]
    origin={l['rank']:l['origin'] for l in read(p/'full.json')}
    by_origin={}
    for tag in set(origin.values()):
        q=[x for x in g if origin[x['rank']]==tag]
        by_origin[tag]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),oracle_sheet=max(x['correct_sheet'] for x in q))
    Path(output).write_text(json.dumps(dict(arms=out,layouts=small,base_top3_max=base_max,jointly_reaching_base_max=len(jointly),by_origin=by_origin,ocr=read(p/'scores.json')),indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in ['key','initial','previous','private','control','review','output']:a.add_argument(x)
    run(**vars(a.parse_args()))
