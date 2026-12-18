"""Inventory verified DARPA mirror archives. Coarse components are not truth labels."""
import argparse, csv,hashlib,io,json,re,zipfile
from pathlib import Path
import cv2,numpy as np
from PIL import Image

def components(im):
 rgb=np.asarray(im.convert('RGB'));g=rgb[::2,::2,1].astype(np.int16);b=rgb[::2,::2,2].astype(np.int16);fg=((g>b-20)|(g>95)).astype('uint8')
 fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,_,st,_=cv2.connectedComponentsWithStats(fg,8)
 out=[];titles=0
 for x,y,w,h,a in st[1:]:
  if a<100:continue
  if x<700 and y<250 and a>75000:titles+=1;continue
  # coarse bounding boxes; prior thresholds are review flags only
  flagged=bool(a>10000 or w>165 or h>268 or min(w,h)<5)
  out.append([int(x*2),int(y*2),int(w*2),int(h*2),int(a*4),int(flagged)])
 return out,titles

def inventory(folder,out):
 out.mkdir(exist_ok=True,parents=True);report={};cv2.setNumThreads(2)
 with (out/'regions.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['puzzle','sheet','region','x','y','w','h','approx_area','review'])
  for path in sorted(folder.glob('puzzle*.zip')):
   with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    sheets=[]
    for name in sorted(n for n in z.namelist() if n.lower().endswith('.tif')):
     data=z.read(name);im=Image.open(io.BytesIO(data));rs,titles=components(im)
     for i,r in enumerate(rs,1):w.writerow([path.stem,name,i,*r])
     row=dict(name=name,size=list(im.size),sha256=hashlib.sha256(data).hexdigest(),regions=len(rs),review=sum(r[-1] for r in rs),title=titles);sheets.append(row);print(path.stem,row['regions'],row['review'],titles,flush=True)
    with path.open('rb') as b:sha=hashlib.file_digest(b,'sha256').hexdigest()
    report[path.stem]=dict(url='http://www.johnculp.net/sc/dnloads/'+path.name,bytes=path.stat().st_size,sha256=sha,scans=len(sheets),regions=sum(x['regions'] for x in sheets),review=sum(x['review'] for x in sheets),sheets=sheets)
 path=folder/'lsu_DocDataset.zip'
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None; groups={}
  for n in z.namelist():
   m=re.fullmatch(r'DocDataset/stripes/(real[^/]+)/([0-9]+)\.png',n)
   if m:groups.setdefault(m[1],[]).append(int(m[2]))
  report['DocDataset']=dict(url='https://www.ece.lsu.edu/xinli/DocReassembly/data/DocDataset.zip',bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),groups={k:len(v) for k,v in sorted(groups.items())},physical_strips=sum(map(len,groups.values())))
 (out/'inventory.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args();inventory(a.folder,a.out)
