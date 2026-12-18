"""Frozen C separation study; optional oracle partition diagnostic only after agent decisions."""
import argparse,json,tempfile
from pathlib import Path
import numpy as np
from evaluate_s10c import evaluate
from physical_s10a import load_key
from partition_s10o import layout_search
from feedback_s10e import read,matrices
from global_s10h import record

def run(key,inventory,pred,private,review,exe,output):
    p=Path(private);r=Path(review);readj=lambda x:json.loads(Path(x).read_text())
    data=readj(p/'full.json')+readj(p/'retained.json');mp=readj(p/'map.json')
    for a,num in [('joint',95),('split',96)]:
        choices=readj(r/a/'choices.json')['C']['ranking'];assert sorted(choices)==list('UVW')
        data.extend(dict(mp[a][lab],arm=num,rank=k+1) for k,lab in enumerate(choices))
    # Post-freeze diagnostic, uses truth only for page membership, never tile position.
    ids=[x['id'] for x in read(inventory) if x['group']=='C'];H,V=matrices(ids,[x for x in read(pred) if x['group']=='C'])
    kr={x['id']:x['sheet'] for x in load_key(key) if x['present']=='1' and x['group']=='C'}
    z=np.array([int(kr[i]=='D') for i in ids]);assert sum(z)==32
    raw=layout_search(H,V,[z,z,z],exe,p/'oracle_partition',True)
    # Do NOT render these into blind-review directories or put key memberships in public repo.
    data.extend(record('C',97,k+1,b,ids,H,V) for k,(b,_,_) in enumerate(raw))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'layouts.json';path.write_text(json.dumps(data));rows=evaluate(key,path)['layouts']
    out={}
    for a in sorted(set(x['arm'] for x in rows)):
        q=sorted([x for x in rows if x['arm']==a],key=lambda x:x['rank'])
        top=max(q,key=lambda x:x['objective']) if a==97 else q[0]
        if a==90:out[a]=dict(count=len(q),sheet_counts=[x['correct_sheet'] for x in q]);continue
        out[a]=dict(count=len(q),oracle_pairs=max(x['correct_pairs'] for x in q),oracle_positions=max(x['exact_positions'] for x in q),oracle_sheet=max(x['correct_sheet'] for x in q),top1=top)
    meta=readj(p/'scores.json')
    Path(output).write_text(json.dumps(dict(arms=out,layouts=[x for x in rows if x['arm']!=90],budget={a:{k:m[k] for k in ['starts','steps_per_start','valid_proposals','unique','new_ocr']} for a,m in meta.items() if a in ['joint','split']},oracle_valid_proposals=sum(v for _,_,v in raw)),indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in ['key','inventory','pred','private','review','exe','output']:a.add_argument(x)
    run(**vars(a.parse_args()))
