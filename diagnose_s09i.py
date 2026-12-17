"""Explain changes by measuring rank against other distinct pieces on a given side."""
from rank_s09i import OUT, np, sys, Path, ranking, write
from control_s09i import MODES
from eval_s09i import verify, evaluate, read

def ranks(v,i,j):
    order=np.argsort(-v[i],kind='stable')
    k=int(np.flatnonzero(order==j)[0])
    return 1+len(set(order[:k]//2)-{j//2})

def run(prev,work):
    verify('control_pre',OUT.parents[1]);verify('control_frozen',work);verify('frozen',work)
    stats,_,pairs=evaluate(work,MODES)
    write(OUT/'controls.csv',stats);write(OUT/'controls_pairs.csv',pairs)
    with np.load(prev/'peaks.npz') as z:y,s,x=z['y'][:,:,0],z['s'][:,:,0],z['x']
    with np.load(work/'features.npz') as z:d,c=z['direction'],z['contour']
    cc=ranking(s+.42*c);joint=ranking(s+.30*d+.42*c)
    rows=[]
    for r in read(OUT/'directions.csv'):
        i=(int(r['src'])-1)*2+int(r['side']=='L')
        j=(int(r['dst'])-1)*2+((i%2)^int(r['turn']))
        rows.append(dict(src=r['src'],dst=r['dst'],lag=y[i,j],base_rank=ranks(x,i,j),
             contour_rank=ranks(cc,i,j),joint_rank=ranks(joint,i,j),
             base_turn=int(x[i,j]>=x[i,j^1]),joint_turn=int(joint[i,j]>=joint[i,j^1]),
             direction=round(float(d[i,j]),5),contour=round(float(c[i,j]),5),
             base_pick=r['base'],joint_pick=r['joint']))
    write(OUT/'ranks.csv',rows)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
