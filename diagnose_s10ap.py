"""Post-test diagnostic of synthetic-to-real score shift (no prediction changes)."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from learn_s10ap import load_images,extract,pad,feat,infer
from evaluate_s10al import directions,verify

def run(folder,keydir,wide,pred,modeldir,tol,min_rows):
 for p,m in [(keydir,'key.sha256'),(wide,'predictions.sha256'),(pred,'predictions.sha256'),(modeldir,'model.sha256')]:verify(p,m)
 p=json.loads((pred/'predictions.json').read_text());w=json.loads((wide/'predictions.json').read_text());m=json.loads((modeldir/'model.json').read_text());ids=p['ids'];scale=p['scale'];ix={k:i for i,k in enumerate(ids)};h={r['id']:int(r['rect_h']) for r in csv.DictReader((folder/'pieces.csv').open())};rows=directions(json.loads((keydir/'key.json').read_text()),h);raw=dict(load_images(folder,scale));data=[]
 for root,b,v,l in rows:
  a,u=root.split(':');i=2*ix[a]+int(u);j=2*ix[b]+v;v1=raw[a];v2=raw[b];v1=v1[::-1,::-1].copy() if int(u) else v1;v2=v2[::-1,::-1].copy() if v else v2;R=extract(v1,True);L,length=pad([extract(v2,False)]);lags=[s for q,s in w['coverage'][i] if q==j and abs(s-l*scale)<=tol*scale]
  if not lags:continue
  f,ok=feat(R,L,np.zeros(len(lags),int),np.array(lags),length,min_rows);scores=np.where(ok,infer(f,m),0);best=int(np.argmax(scores));leader=p['predictions']['model'][i][0];data.append(dict(root=root,dst=b,known_max=float(scores[best]),leader=float(leader['score']),lag=int(lags[best]),known_ink=float(f[best,9]),known_grid=float(f[best,11])))
 res=dict(n=len(data),known_median=float(np.median([d['known_max'] for d in data])),leader_median=float(np.median([d['leader'] for d in data])),known_beat_05=sum(d['known_max']>=.5 for d in data),blank_score=float(infer(np.zeros((1,14),'f'),m)[0]),rows=data);(pred/'diagnostic.json').write_text(json.dumps(res,indent=2)+'\n');print({k:v for k,v in res.items() if k!='rows'})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('paths',nargs=5,type=Path);p.add_argument('tol',type=float);p.add_argument('min_rows',type=int);a=p.parse_args();run(*a.paths,a.tol,a.min_rows)
