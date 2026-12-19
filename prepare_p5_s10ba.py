"""Prepare unlabelled P5 geometry before transfer; no reference images accessed."""
import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
from segment_s10al import segment,rectify

def run(src,out):
 out.mkdir(exist_ok=True,parents=True);(out/'pieces').mkdir(exist_ok=True);rows=[];views=[];cv2.setNumThreads(2)
 with zipfile.ZipFile(src) as z:
  assert z.testzip() is None
  for si,n in enumerate(sorted(n for n in z.namelist() if n.lower().endswith('.tif')),1):
   rgb=np.asarray(Image.open(io.BytesIO(z.read(n))).convert('RGB'));regions=segment(rgb);v=Image.fromarray(rgb.copy());draw=ImageDraw.Draw(v)
   for j,(x,y,w,h,area,m) in enumerate(regions,1):
    name=f'P5-{si}-{j:03}';crop,angle=rectify(rgb[y:y+h,x:x+w],m);p=out/'pieces'/f'{name}.png';Image.fromarray(crop).save(p);rh,rw=crop.shape[:2];rows.append(dict(id=name,sheet=n,x=x,y=y,w=w,h=h,area=area,rect_w=rw,rect_h=rh,angle=round(angle,4),review=int(rw>180 or rw<10 or rh<25 or rh>1300),sha256=hashlib.sha256(p.read_bytes()).hexdigest()));draw.rectangle((x,y,x+w,y+h),outline='cyan',width=4)
   v.thumbnail((1300,1000));views.append(v)
 with (out/'pieces.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 c=Image.new('RGB',(max(v.width for v in views),sum(v.height for v in views)),'white');y=0
 for v in views:c.paste(v,(0,y));y+=v.height
 c.save(out/'segments.jpg',quality=90);report=dict(regions=len(rows),review=sum(x['review'] for x in rows),width=np.percentile([x['rect_w'] for x in rows],[0,10,50,90,100]).tolist(),height=np.percentile([x['rect_h'] for x in rows],[0,10,50,90,100]).tolist(),by_sheet={str(k):sum(r['id'].startswith(f'P5-{k}-') for r in rows) for k in range(1,len(views)+1)},pieces_csv_sha256=hashlib.sha256((out/'pieces.csv').read_bytes()).hexdigest());(out/'inventory.json').write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
