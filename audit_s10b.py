"""Audit accepted adjacencies for global placement consistency without a truth key."""
import argparse, csv, json
from collections import defaultdict, deque
from physical_s10a import DIRECTIONS, OPPOSITE

def audit(inventory,predictions):
    with open(inventory,encoding='utf-8-sig',newline='') as f: inv=list(csv.DictReader(f))
    with open(predictions,encoding='utf-8-sig',newline='') as f: pred=list(csv.DictReader(f))
    groups=defaultdict(set)
    for r in inv: groups[r['group']].add(r['id'])
    edges=defaultdict(dict)
    for r in pred:
        if r['accepted']!='1':continue
        g,a,b,d=[r[k] for k in ('group','from_id','to_id','direction')]
        if a==b or a not in groups[g] or b not in groups[g] or d not in DIRECTIONS:raise ValueError(r)
        for x,dd,y in ((a,d,b),(b,OPPOSITE[d],a)):
            if (x,dd) in edges[g] and edges[g][x,dd]!=y:raise ValueError('local conflict')
            edges[g][x,dd]=y
    report={}
    for g,ids in groups.items():
        seen=set();sizes=[];bad=0;collisions=0;maxspan=0
        for anchor in sorted(ids):
            if anchor in seen:continue
            q=deque([anchor]);pos={anchor:(0,0)};valid=True
            while q:
                a=q.popleft()
                for d,(dy,dx) in DIRECTIONS.items():
                    b=edges[g].get((a,d))
                    if b is None:continue
                    p=pos[a][0]+dy,pos[a][1]+dx
                    if b in pos:
                        if pos[b]!=p:valid=False
                    else:pos[b]=p;q.append(b)
            seen.update(pos);sizes.append(len(pos))
            occupied=len(set(pos.values()));collisions+=len(pos)-occupied
            if len(pos)!=occupied:valid=False
            if not valid:bad+=1
            maxspan=max(maxspan, max(y for y,x in pos.values())-min(y for y,x in pos.values())+1,max(x for y,x in pos.values())-min(x for y,x in pos.values())+1)
        report[g]={'pieces':len(ids),'components':len(sizes),'largest_component':max(sizes,default=0),'sizes':sorted(sizes,reverse=True),'inconsistent_components':bad,'position_collisions':collisions,'max_component_span':maxspan}
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('inventory');p.add_argument('predictions');a=p.parse_args();print(json.dumps(audit(a.inventory,a.predictions),indent=2))
