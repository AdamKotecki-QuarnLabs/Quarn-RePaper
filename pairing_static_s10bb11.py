"""Inert parsing limited to the exact PairingNet real-dataset SHA, no deserialization."""
import pickletools,hashlib
from pathlib import Path
def read_exact(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!='6eace4e695749492dc18eb62667655657b43edb689c506cdcb7878f97c3bbfb2':raise ValueError("Unexpected SHA256")
    if not __debug__:raise RuntimeError("Run with assertions enabled")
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
    return d
