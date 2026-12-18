"""Evaluate only after independent rankings and candidate files have been frozen."""
import argparse,json,tempfile
from pathlib import Path
from evaluate_s10c import evaluate
from scipy.stats import spearmanr
def evaluate_run(key,initial,private,review):
    p=Path(private);r=Path(review)
    read=lambda x:json.loads(Path(x).read_text())
    data=read(initial)+read(p/'full.json')+read(p/'retained.json')
    mp=read(p/'map.json');sc=read(p/'scores.json')
    for arm,num in [('geometry',54),('multi',55)]:
        choices=read(r/arm/'choices.json')
        for g in 'ABC':
            labels=choices[g]['ranking'];assert sorted(labels)==list('UVW')
            for k,lab in enumerate(labels):
                data.append(dict(mp[g][arm][lab],arm=num,rank=k+1))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'layouts.json';path.write_text(json.dumps(data))
        rows=evaluate(key,path)['layouts']
    out={};small=[]
    for g in 'ABC':
        group=[x for x in rows if x['group']==g];out[g]={}
        for a in sorted(set(x['arm'] for x in group)):
            q=[x for x in group if x['arm']==a]
            q.sort(key=lambda x:x['rank'])
            out[g][a]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),top1=q[0])
            if a!=50:small.extend(q)
        short=sorted([x for x in group if x['arm']==51],key=lambda x:x['rank'])
        correlations={}
        for metric in ['geometry','boundary','ocr']:
            x=[k[metric] for k in sc[g]['shortlist']]
            correlations[metric]={}
            for target in ['correct_pairs','exact_positions']:
                y=[k[target] for k in short]
                correlations[metric][target]=float(spearmanr(x,y).statistic) if len(set(x))>1 and len(set(y))>1 else None
        out[g]['exploratory_spearman']=correlations
    return dict(groups=out,layouts=small)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for x in ['key','initial','private','review','output']:p.add_argument(x)
    a=p.parse_args();Path(a.output).write_text(json.dumps(evaluate_run(a.key,a.initial,a.private,a.review),indent=2,allow_nan=False))
