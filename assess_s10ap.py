"""Evaluate frozen visual choices, partial key only; abstention retains baseline."""
import argparse,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(root,out):
 stats={};detail=[]
 for mode in ('natural','enriched'):
  verify(out,mode+'_choices.sha256');choices=json.loads((out/(mode+'_choices.json')).read_text());rr=[]
  for dataset,folder,keydir,scale,tolerance in [('p2','al','al',.5,28.6),('p3','am/p3','an',1,10)]:
   source=root/'ao'/dataset;verify(source,'predictions.sha256');pred=json.loads((source/'predictions.json').read_text());ids=pred['ids'];ix={k:i for i,k in enumerate(ids)};keydir=root/keydir;verify(keydir,'key.sha256');h={r['id']:int(r['rect_h']) for r in csv.DictReader((root/folder/'pieces.csv').open())};key={(ix[i.split(':')[0]]*2+int(i.split(':')[1]),ix[b]*2+v):l*scale for i,b,v,l in directions(json.loads((keydir/'key.json').read_text()),h)};maps=(root/'ao'/('blind_'+dataset)) if mode=='natural' else out/('enriched_'+dataset);verify(maps,'mapping.sha256');maps=json.loads((maps/'mapping.json').read_text());t=tolerance*scale
   for case,m in maps.items():
    i=m['root'];opts=m['options'];truth=[(i,o['j']) in key and abs(o['lag']-key[(i,o['j'])])<=t for o in opts];truth2=[o.get('k') is not None and (o['j'],o['k']) in key and abs(o['lag2']-key[(o['j'],o['k'])])<=t for o in opts];b=max(range(3),key=lambda j:opts[j]['score']) if mode=='natural' else next(j for j in range(3) if opts[j]['base']);c=choices[dataset+'-'+case];a='ABC'.index(c['choice']) if c['choice']!='abstain' else None;fallback=a if a is not None else b
    rr.append(dict(dataset=dataset,case=case,kind=m.get('kind','natural'),choice=c['choice'],confidence=c['confidence'],available=any(truth),baseline=int(truth[b]),agent=int(truth[a]) if a is not None else 0,fallback=int(truth[fallback]),both=int(truth[a] and truth2[a]) if a is not None else 0,replaced=a is not None and a!=b,confirmed_options=sum(truth)))
  def summary(rs):
   return dict(cases=len(rs),available=sum(r['available'] for r in rs),baseline=sum(r['baseline'] for r in rs),agent=sum(r['agent'] for r in rs),fallback=sum(r['fallback'] for r in rs),abstain=sum(r['choice']=='abstain' for r in rs),replaced=sum(r['replaced'] for r in rs),recovered=sum(r['fallback'] and not r['baseline'] for r in rs),lost=sum(r['baseline'] and not r['fallback'] for r in rs),both=sum(r['both'] for r in rs))
  stats[mode]={'all':summary(rr),**{d:summary([r for r in rr if r['dataset']==d]) for d in ('p2','p3')},**{k:summary([r for r in rr if r['kind']==k]) for k in ('preservation','recovery') if mode=='enriched'}};detail.extend(dict(r,mode=mode) for r in rr)
 (out/'blind_result.json').write_text(json.dumps(stats,indent=2)+'\n');(out/'blind_detail.json').write_text(json.dumps(detail,indent=2)+'\n');print(stats)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.root,a.out)
