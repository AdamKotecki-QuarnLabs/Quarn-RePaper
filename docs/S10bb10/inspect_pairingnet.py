"""Inert parser for this exact public protocol-3 pickle; no object loading/call execution.
GLOBAL -> string tag; REDUCE -> typed symbolic dict; BUILD -> stored data.
Reject any opcode/global/constructor/state outside expected schema.
"""
import json, pickletools, hashlib, collections, pathlib, sys
P=pathlib.Path(sys.argv[1])
raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='6eace4e695749492dc18eb62667655657b43edb689c506cdcb7878f97c3bbfb2'
mark=object();stack=[];memo={}
globals_ok={'numpy.core.multiarray _reconstruct','numpy ndarray','numpy dtype'}
def take_mark():
    pos=len(stack)-1
    while stack[pos] is not mark:pos-=1
    result=stack[pos+1:];del stack[pos:];return result
for op,a,pos in pickletools.genops(raw):
    n=op.name
    if n=='PROTO':assert a==3
    elif n=='EMPTY_DICT':stack.append({})
    elif n=='EMPTY_LIST':stack.append([])
    elif n=='MARK':stack.append(mark)
    elif n in ('BINUNICODE','BININT','BININT1','BININT2','SHORT_BINBYTES','BINBYTES'):stack.append(a)
    elif n=='NEWFALSE':stack.append(False)
    elif n=='NEWTRUE':stack.append(True)
    elif n=='NONE':stack.append(None)
    elif n in ('BINPUT','LONG_BINPUT'):assert a not in memo;memo[a]=stack[-1]
    elif n in ('BINGET','LONG_BINGET'):stack.append(memo[a])
    elif n.startswith('TUPLE') and n[-1:].isdigit():
        k=int(n[-1]);v=tuple(stack[-k:]);del stack[-k:];stack.append(v)
    elif n=='TUPLE':stack.append(tuple(take_mark()))
    elif n=='GLOBAL':
        assert a in globals_ok;stack.append(('GLOBAL',a))
    elif n=='REDUCE':
        args=stack.pop();global_=stack.pop()
        assert isinstance(global_,tuple) and len(global_)==2 and global_[0]=='GLOBAL'
        if global_[1]=='numpy.core.multiarray _reconstruct':
            assert args==(('GLOBAL','numpy ndarray'),(0,),b'b')
            stack.append({'type':'array'})
        elif global_[1]=='numpy dtype':
            assert len(args)==3 and args[0] in ('i8','u1') and args[1:]==(False,True)
            stack.append({'type':'dtype','code':args[0]})
        else: raise ValueError(global_)
    elif n=='BUILD':
        state=stack.pop();obj=stack[-1]
        assert isinstance(state,tuple) and isinstance(obj,dict)
        if obj['type']=='array':
            assert len(state)==5 and state[0]==1 and isinstance(state[1],tuple) and state[2]['type']=='dtype' and isinstance(state[3],bool) and isinstance(state[4],bytes)
            from math import prod
            itemsize={'u1':1,'i8':8}[state[2]['code']]
            assert all(type(x)==int and x>=0 for x in state[1]) and prod(state[1])*itemsize==len(state[4])
            obj.update(shape=state[1],dtype=state[2],fortran=state[3],data=state[4])
        elif obj['type']=='dtype':
            assert len(state)==8 and state[0]==3 and state[1] in ('<','|') and state[2:]==(None,None,None,-1,-1,0);obj.update(byteorder=state[1])
        else:raise ValueError(obj['type'])
    elif n=='APPENDS':
        vals=take_mark();assert isinstance(stack[-1],list);stack[-1].extend(vals)
    elif n=='SETITEMS':
        vals=take_mark();assert len(vals)%2==0 and isinstance(stack[-1],dict);stack[-1].update(zip(vals[::2],vals[1::2]))
    elif n=='STOP':assert len(stack)==1 and pos==len(raw)-1;break
    else:raise ValueError((n,pos))
d=stack[0]
assert isinstance(d,dict)
def describe(v):
    if isinstance(v,dict) and v.get('type')=='array':return {'shape':v['shape'],'dtype':v['dtype']['code'],'data_bytes':len(v['data'])}
    if isinstance(v,list):return {'count':len(v),'types':dict(collections.Counter(type(x).__name__ for x in v)), 'first':[describe(x) for x in v[:3]]}
    if isinstance(v,tuple):return [describe(x) for x in v]
    if isinstance(v,(str,int,bool,type(None))):return v
    return type(v).__name__
r={k:describe(v) for k,v in d.items()}
print(json.dumps(r,indent=2))
P.with_suffix('.metadata.json').write_text(json.dumps(r,indent=2))
import struct
def ints(a):
    assert a['dtype']['code']=='i8' and a['dtype']['byteorder']=='<' and not a['fortran']
    return [v[0] for v in struct.iter_unpack('<q',a['data'])]
n=len(d['img_all']);pairs=d['GT_pairs'];pcds=d['full_pcd_all'];imgs=d['img_all'];shapes=d['shape_all']
N=len(pairs);pairset={tuple(sorted(p)) for p in pairs};assert all(len(p)==2 and 0<=p[0]<n and 0<=p[1]<n and p[0]!=p[1] for p in pairs)
assert len(pairset)==N
print('shape examples', [(ints(sh),im['shape']) for sh,im in zip(shapes[:5],imgs[:5])]);shape_matches=sum(tuple(ints(sh))==im['shape'] for sh,im in zip(shapes,imgs))
source=d['source_ind'];target=d['target_ind']
coverage=[];valid_index=0;point_bounds_xy=0;point_bounds_yx=0
for (a,b),i,j in zip(pairs,source,target):
    x,y=ints(i),ints(j)
    assert len(x)==len(y)>0
    valid_index+=int(min(x)>=0 and min(y)>=0 and max(x)<pcds[a]['shape'][0] and max(y)<pcds[b]['shape'][0])
    coverage.append(len(x))
for im,points in zip(imgs,pcds):
    h,w,c=im['shape'];assert c==3
    vals=ints(points);x=vals[::2];y=vals[1::2]
    point_bounds_xy+=int(min(x)>=0 and min(y)>=0 and max(x)<w and max(y)<h)
    point_bounds_yx+=int(min(x)>=0 and min(y)>=0 and max(x)<h and max(y)<w)
parents=list(range(n))
def f(i):
    if parents[i]!=i:parents[i]=f(parents[i])
    return parents[i]
for a,b in pairs:parents[f(a)]=f(b)
components=collections.Counter(f(i) for i in range(n))
details={'images':n,'pairs':N,'unique_unordered_pairs':len(pairset),'unique_folder_names':len(set(d['pair_folder_name'])),'shape_WH_matches':sum(tuple(ints(sh))==(im['shape'][1],im['shape'][0],im['shape'][2]) for sh,im in zip(shapes,imgs)),'valid_correspondence_index_pairs':valid_index,'correspondence_points_total':sum(coverage),'correspondence_points_per_pair_min':min(coverage),'correspondence_points_per_pair_max':max(coverage),'all_contours_in_image_xy':point_bounds_xy,'all_contours_in_image_yx':point_bounds_yx,'pixels_min':min(im['shape'][0]*im['shape'][1] for im in imgs),'pixels_max':max(im['shape'][0]*im['shape'][1] for im in imgs),'heights':[min(im['shape'][0] for im in imgs),max(im['shape'][0] for im in imgs)],'widths':[min(im['shape'][1] for im in imgs),max(im['shape'][1] for im in imgs)],'graph_connected_components':len(components),'isolated_fragments':sum(x==1 for x in components.values()),'no_page_id_field':True,'no_originals_field':True,'no_independent_key_review':True}
print(json.dumps(details,indent=2));P.with_suffix('.details.json').write_text(json.dumps(details,indent=2))
