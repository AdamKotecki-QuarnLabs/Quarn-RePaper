"""Parse the page hypotheses and repackage them without access to origin labels."""
import re,sys
from pathlib import Path
from PIL import Image
from collections import defaultdict
OUT=Path(__file__).parent/'docs/S09c2'

def parse(text,n=1231):
    raw=defaultdict(set)
    for s in text.splitlines():
        m=re.fullmatch(r'\s*(\d+)\s+([A-Z.]+)\s*',s)
        if m:raw[int(m[1])].add(m[2])
    labels=[];rejected=[]
    for i in range(1,n+1,20):
        size=min(20,n-i+1)
        if len(raw[i])!=1 or len(next(iter(raw[i])))!=size:
            rejected.append(i)
            labels.extend('.'*size)
        else:
            labels.extend(next(iter(raw[i])))
    return labels,rejected

def regroup(source,dest):
    labels,rejected=parse((OUT/'c_response.txt').read_text())
    dest.mkdir(exist_ok=True)
    data=defaultdict(list)
    for i,group in enumerate(labels):
        if i%100==0:im=Image.open(source/f'{1+i//100:02d}.png')
        if group=='.':continue
        x=(i%20)*75;y=(i%100//20)*363
        data[group].append(im.crop((x,y,x+75,y+363)))
    print('rejected',rejected)
    for group,tiles in sorted(data.items()):
        for k in range(0,len(tiles),100):
            board=Image.new('RGB',(1500,363*((min(len(tiles)-k,100)+19)//20)),'#293d50')
            for pos,tile in enumerate(tiles[k:k+100]):
                board.paste(tile,((pos%20)*75,pos//20*363))
            path=dest/f'{group}{1+k//100}.png'
            board.save(path)
        print(group,len(tiles),path.name)
if __name__=='__main__':regroup(*map(Path,sys.argv[1:]))
