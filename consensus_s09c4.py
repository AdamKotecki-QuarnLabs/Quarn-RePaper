"""Exploratory reciprocal ranking on the same proposed shape neighbors."""
from search_s09c4 import *
from scipy.special import softmax

def consensus(items,groups,edges,native):
    pair={};neigh=defaultdict(set)
    for (axis,i,j),(x,y,err) in edges.items():
        a,b=i//2,j//2
        score=intensity(items,groups,i,j,x,y,axis,native)
        if (a,b) not in pair:
            # Convert local evidence to relative weights in both directions.
            rel=np.sqrt(softmax(score/.38,axis=1)*softmax(score/.38,axis=0))
            pair[a,b]=rel;pair[b,a]=rel.T
            neigh[a].add(b);neigh[b].add(a)
    results=defaultdict(list)
    for (axis,i,j),(x,y,err) in edges.items():
        a,b=i//2,j//2
        score=pair[a,b]
        indirect=np.zeros_like(score)
        for m in neigh[a]&neigh[b]:
            hop=pair[a,m]@pair[m,b]
            indirect=np.maximum(indirect,hop)
        S=(score+.66*indirect)/(1+err*10)
        for forward in (True,False):
            first,second,dx,dy,values=(i,j,x,y,S) if forward else (j,i,-x,-y,S.T)
            ah,aw=groups[first//2][0].shape
            bh,bw=groups[second//2][0].shape
            for row,(k,f) in enumerate(groups[first//2][1]):
                rev=f^(first%2)
                side=('RL' if axis==0 else 'BT')[int(not forward)^rev]
                xp,yp=(dx,dy) if not rev else (aw-dx-bw,ah-dy-bh)
                for col,(t,g) in enumerate(groups[second//2][1]):
                    rot=rev^g^(second%2)
                    results[k].append((round(float(values[row,col]),5),t,side,rot,round(xp,3),round(yp,3)))
    return results

if __name__=='__main__':
    folder,lib,dest=map(Path,sys.argv[1:])
    items,groups=load(folder)
    edges,native=geometry(groups,lib)
    write(consensus(items,groups,edges,native),len(items),dest)
    print(dest,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
