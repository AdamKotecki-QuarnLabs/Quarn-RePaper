"""Measure frozen C generation, shortlist retention and independent blind choice."""
import argparse,json,tempfile
from pathlib import Path
from evaluate_s10c import evaluate
def run(key,initial,private,review,output):
    p=Path(private);r=Path(review);read=lambda x:json.loads(Path(x).read_text())
    data=[x for x in read(initial) if x['group']=='C']+read(p/'full.json')+read(p/'retained.json')
    mp=read(p/'map.json');sc=read(p/'scores.json')
    for arm,num in [('control',65),('diverse',66)]:
        choice=read(r/arm/'choices.json')
        labels=choice['C']['ranking'];assert sorted(labels)==list('UVW')
        data.extend(dict(mp[arm][lab],arm=num,rank=k+1) for k,lab in enumerate(labels))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'layouts.json';path.write_text(json.dumps(data))
        rows=evaluate(key,path)['layouts']
    out={};small=[]
    for a in sorted(set(x['arm'] for x in rows)):
        q=sorted([x for x in rows if x['arm']==a],key=lambda x:x['rank'])
        out[a]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),oracle_sheet=max(x['correct_sheet'] for x in q),top1=q[0])
        if a!=60:small.extend(q)
    Path(output).write_text(json.dumps(dict(arms=out,layouts=small,ocr_budget={x:len(sc[x]) for x in ['control','diverse']},unique_ocr=sc['unique_ocr']),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ['key','initial','private','review','output']:p.add_argument(x)
    run(**vars(p.parse_args()))
