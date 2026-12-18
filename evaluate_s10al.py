"""Evaluate frozen P2 predictions against independent, partial lateral pair key."""
import argparse,csv,json,hashlib
from pathlib import Path

def load(p):return json.loads(p.read_text())
def verify(folder,manifest):
 for l in (folder/manifest).read_text().splitlines():
  h,n=l.split();assert hashlib.sha256((folder/n).read_bytes()).hexdigest()==h,n

def directions(key,heights):
 rows=[]
 for d in key:
  a,b=d['src'],d['dst'];u,v=d['src_turn'],d['dst_turn'];lag=d['lag'];rows.extend([(f'{a}:{u}',b,v,lag),(f'{b}:{v^1}',a,u^1,lag+heights[b]-heights[a])])
 return rows

def compare(rows,pred):
 result={}
 for k in (1,3,12):
  result[str(k)]={'identity':0,'aligned':0}
  for i,b,v,lag in rows:
   opts=pred.get(i,[])[:k];matched=[r for r in opts if r['dst']==b and r['turn']==v];result[str(k)]['identity']+=bool(matched);result[str(k)]['aligned']+=any(abs(r['lag']-lag)<=28.6 for r in matched)
 return result

def run(folder):
 verify(folder,'predictions.sha256');verify(folder,'key.sha256');key=load(folder/'key.json');pred=load(folder/'predictions.json');h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};rows=directions(key,h);res={'pairs':len(key),'directions':len(rows),'roots':len(set(x[0] for x in rows)),'baseline':compare(rows,pred)};contour={i:sorted(opts,key=lambda r:(-(r['contour'] if r['contour'] is not None else -1),r['rank'])) for i,opts in pred.items()};res['contour_only_diagnostic']=compare(rows,contour);(folder/'evaluation.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);run(p.parse_args().folder)
