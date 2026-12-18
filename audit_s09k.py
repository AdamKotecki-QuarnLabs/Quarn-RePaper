"""Post-lock partial reference audit of context witnesses."""
from eval_s09k import OUT,verify,read,write
from pathlib import Path
import sys
def edges(w):
    i,j,k,l=(int(w[x]) for x in ('i','j','k','l'))
    def directed(a,b,axis):
        return (axis,str(a//2+1),str(b//2+1),('RL' if axis=='X' else 'BT')[a%2],str(a%2^b%2))
    return (directed(i,j,'X'),directed(i,k,'Y'),directed(j,l,'Y'),directed(k,l,'X'))
def run(work):
    verify(work)
    ref=[r for r in read(OUT.parent/'S09e/pairs.csv') if r['mode']=='combined']
    by={(r['axis'],r['src'],r['dst'],r['side'],r['turn']) for r in ref}
    rows=[]
    for w in read(work/'witnesses.csv'):
        e=edges(w);match=[int(k in by) for k in e]
        rows.append(dict(**w,target_known=match[0],left_known=match[1],right_known=match[2],other_known=match[3],known_edges=sum(match)))
    write(OUT/'witness_audit.csv',rows)
    print({k:sum(r['known_edges']==k for r in rows) for k in range(5)})
    print('gains witnesses:',[(r['i'],r['j'],r['known_edges']) for r in rows if (r['i'],r['j']) in [('48','95'),('49','305'),('304','48')]])
if __name__=='__main__':run(Path(sys.argv[1]))
