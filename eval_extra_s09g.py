"""Supplemental controls and DARPA checks after freezing predictions."""
from eval_s09g import verify,OUT,read,write,describe,summarize,key,geometry,bank,strips,np,sys,Path,hashlib
from controls_s09g import CONTROLS

def locked(name):
    for line in (OUT/(name+'.sha256')).read_text().splitlines():
        h,f=line.split()
        assert hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest()==h

def control(path):
    verify();locked('ctrl_pre');locked('ctrl');locked('interior_pre');locked('int_frozen')
    pos,q=key()
    imgs=bank(strips(path/'test.png'))
    _,ref=geometry(pos,imgs)
    metrics=[];trace=[]
    with np.load(OUT/'blind.npz') as z:
        for mode in CONTROLS+('interior','inset'):
            t=z['baseline_lag'] if mode=='old_cnn' else z['lines_lag']
            items=describe(mode,'control30',read(OUT/(mode+'.csv')),t,ref,q)
            trace.extend(items);metrics.append(summarize(items))
    write(OUT/'controls.csv',metrics);write(OUT/'details.csv',trace)

def darpa():
    locked('darpa_pre');locked('darpa_frozen')
    targets=[r for r in read(OUT.parent/'S09d/darpa_pairs.csv') if r['mode']=='soft']
    assert len(targets)==132
    metrics=[];trace=[]
    for mode in ('replay','net','mixed'):
        pred=read(OUT/('darpa_'+mode+'.csv'))
        by={(r['src'],r['dst'],r['side'],r['turn']):r for r in pred}
        from score_s09c2 import physical
        _,_,xy=physical(read(OUT.parent/'S09c2/a_key.csv'))
        with np.load(sys.argv[2]) as z:h=z['h'][::2]
        seq=[]
        for r in targets:
            p=by.get(tuple(r[k] for k in ('src','dst','side','turn')),{})
            rank=int(p.get('rank',0));side_rank=int(p.get('side_rank',0))
            err=''
            if r['axis']=='X' and side_rank:
                a=int(r['a']);b=int(r['b'])
                d=int(p['lag'])-(h[b-1]-h[a-1] if b==int(r['src']) else 0)
                err=round(.21*d-(xy[b][1]-xy[a][1]),3)
            seq.append(dict(mode=mode,axis=r['axis'],src=r['src'],dst=r['dst'],side=r['side'],turn=r['turn'],rank=rank,side_rank=side_rank,error=err))
        trace.extend(seq)
        for group in ('X','Y','XY'):
            data=[r for r in seq if r['axis'] in group]
            hit=[r for r in data if r['rank']]
            metrics.append(dict(mode=mode,axis=group,n=len(data),first=sum(r['rank']==1 for r in data),five=len(hit),
                        side_five=sum(r['side_rank']>0 for r in data),pairs=len({frozenset((r['src'],r['dst'])) for r in hit}),
                        aligned=sum(abs(r['error'])<=6 for r in hit) if group=='X' else ''))
    write(OUT/'cross.csv',metrics);write(OUT/'cross_pairs.csv',trace)
if __name__=='__main__':
    control(Path(sys.argv[1]))
    if len(sys.argv)>2:darpa()
