"""Acquire only verified real data member, never deserialize the pickle."""
import hashlib, pathlib, struct, subprocess, sys, urllib.request, zlib
URL='https://huggingface.co/datasets/AnonymousUser19/Fragments-dataset/resolve/main/Fragments%20dataset.zip'
TOTAL=1_281_822_857
EXPECTED_PKL='6eace4e695749492dc18eb62667655657b43edb689c506cdcb7878f97c3bbfb2'
EXPECTED_MEMBER='e65800d558ebb0ddc4e2ae4e7bc839002a34e0a8d44cda7eaafbccb439257c2d'
MEMBER='Fragments dataset/real_dataset_all.pkl'
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.');root.mkdir(parents=True,exist_ok=True)
def range_get(start,stop):
    r=urllib.request.urlopen(urllib.request.Request(URL,headers={'Range':f'bytes={start}-{stop}'}),timeout=120)
    with r:
        if r.status!=206 or r.headers.get('Content-Range')!=f'bytes {start}-{stop}/{TOTAL}':
            raise RuntimeError('Range/total mismatch')
        data=r.read(stop-start+2)
        if len(data)!=stop-start+1:raise RuntimeError('Length mismatch')
        return data
tail=range_get(TOTAL-65536,TOTAL-1)
eocd_off=tail.rfind(b'PK\x05\x06')
assert eocd_off>=0 and eocd_off+22==len(tail)
eocd=struct.unpack_from('<4s4H2IH',tail,eocd_off);assert eocd[1:3]==(0,0) and eocd[3]==eocd[4] and eocd[7]==0
cdoff=eocd[6]-(TOTAL-len(tail)); assert cdoff>=0 and cdoff+eocd[5]==eocd_off
entries=[];p=cdoff
while p<eocd_off:
    v=struct.unpack_from('<4s6H3I5H2I',tail,p);assert v[0]==b'PK\x01\x02'
    l,e,c=v[10:13];end=p+46+l+e+c
    name=tail[p+46:p+46+l].decode()
    entries.append((name,v,tail[p:end]))
    p=end
assert p==eocd_off and len(entries)==eocd[4]
name,v,entry=next(item for item in entries if item[0]==MEMBER)
assert v[4]==9 and v[7]==0x514c2a90 and v[8]==60_019_111 and v[9]==165_542_245 and v[-1]==5008
start=v[-1];end=min(i[1][-1] for i in entries if i[1][-1]>start)-1
member=range_get(start,end)
assert hashlib.sha256(member).hexdigest()==EXPECTED_MEMBER
local=struct.unpack_from('<4s5H3I2H',member);assert local[0]==b'PK\x03\x04' and local[-2]==len(MEMBER) and member[30:30+local[-2]].decode()==MEMBER
entry=bytearray(entry);struct.pack_into('<I',entry,42,0)
zip_path=root/'real.only.zip';zip_path.write_bytes(member+entry+struct.pack('<4s4H2IH',b'PK\x05\x06',0,0,1,1,len(entry),len(member),0))
subprocess.run(['unzip','-t',str(zip_path)],check=True)
target=root/'real_dataset_all.pkl'
with target.open('wb') as f:subprocess.run(['unzip','-p',str(zip_path),MEMBER],stdout=f,check=True)
data=target.read_bytes();assert zlib.crc32(data)==v[7] and len(data)==v[9] and hashlib.sha256(data).hexdigest()==EXPECTED_PKL
print('verified pickle',target,EXPECTED_PKL)
