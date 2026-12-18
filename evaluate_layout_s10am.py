"""Score only known lateral links, never count unknown links as errors."""
import argparse,csv,json
from pathlib import Path
from evaluate_s10al import directions,verify

def run(src,out):
 verify(src,'key.sha256');verify(out,'layouts.sha256');verify(out,'delayed.sha256');h={x['id']:int(x['rect_h']) for x in csv.DictReader((src/'pieces.csv').open())};rr=directions(json.loads((src/'key.json').read_text()),h);p=json.loads((out/'layouts.json').read_text());p['delayed50']=json.loads((out/'delayed.json').read_text());ref={(a,f'{b}:{t}'):l for a,b,t,l in rr};res={}
 for w,rows in p.items():
  d=dict(first_top1=0,first_top3=0,known_unique_any=0,chains_with_2_known=0);found=set();two=0
  for a,b,t,l in rr:
   ps=rows[a];m=[len(x['nodes'])>1 and x['nodes'][1]==f'{b}:{t}' and abs(x['lags'][0]-l)<=28.6 for x in ps];d['first_top1']+=bool(m and m[0]);d['first_top3']+=any(m)
  for ps in rows.values():
   for x in ps:
    matches=[]
    for a,b,l in zip(x['nodes'],x['nodes'][1:],x['lags']):
     z=ref.get((a,b))
     if z is not None and abs(z-l)<=28.6:matches.append((a,b));found.add((a,b))
    if len(matches)>=2:two+=1
  d['known_unique_any']=len(found);d['chains_with_2_known']=two;res[w]=d
 (out/'layout_evaluation.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
