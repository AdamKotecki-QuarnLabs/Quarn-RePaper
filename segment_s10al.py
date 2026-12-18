"""Full-resolution segmentation of DARPA P2; reference images never used."""
import argparse, csv,hashlib,io,json,zipfile
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw

def segment(rgb):
 g=rgb[:,:,1].astype(np.int16);b=rgb[:,:,2].astype(np.int16)
 fg=((g>b-20)|(g>95)).astype(np.uint8)
 fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
 _,lab,st,_=cv2.connectedComponentsWithStats(fg,8);out=[]
 for i,(x,y,w,h,area) in enumerate(st[1:],1):
  if area<400 or (x<1400 and y<500 and area>300000):continue
  # Fill interior holes but not regions disconnected from component boundary.
  m=(lab[y:y+h,x:x+w]==i).astype(np.uint8);cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(m,cs,-1,1,-1)
  out.append((int(x),int(y),int(w),int(h),int(area),m))
 return sorted(out,key=lambda a:(a[1],a[0]))

def rectify(rgb,mask):
 y,x=np.where(mask);xy=np.column_stack((x,y)).astype(float);c=xy.mean(0);v=np.linalg.eigh(np.cov(xy.T))[1][:,-1];v*=1 if v[1]>=0 else -1;angle=float(np.degrees(np.arctan2(-v[0],v[1])))
 # OpenCV positive rotation maps a downwards/right vector to downwards/vertical at negative angle.
 mat=cv2.getRotationMatrix2D(tuple(c),angle,1);corn=np.array([[0,0],[rgb.shape[1],0],[0,rgb.shape[0]],[rgb.shape[1],rgb.shape[0]]]);p=corn@mat[:,:2].T+mat[:,2];lo=np.floor(p.min(0));hi=np.ceil(p.max(0));mat[:,2]-=lo
 size=tuple((hi-lo).astype(int));m=cv2.warpAffine(mask,mat,size,flags=cv2.INTER_NEAREST);im=cv2.warpAffine(rgb,mat,size,flags=cv2.INTER_LINEAR,borderValue=(255,255,255));ys,xs=np.where(m);a,b,c,d=xs.min(),ys.min(),xs.max()+1,ys.max()+1;m=m[b:d,a:c];im=im[b:d,a:c];return np.dstack((im,m*255)),float(angle)

def run(src,out):
 out.mkdir(exist_ok=True,parents=True);(out/'pieces').mkdir(exist_ok=True);rows=[];views=[];cv2.setNumThreads(2)
 with zipfile.ZipFile(src) as z:
  assert z.testzip() is None
  for si,n in enumerate(sorted(n for n in z.namelist() if n.endswith('.tif')),1):
   rgb=np.asarray(Image.open(io.BytesIO(z.read(n))).convert('RGB'));regions=segment(rgb);v=Image.fromarray(rgb.copy());draw=ImageDraw.Draw(v)
   for j,(x,y,w,h,area,m) in enumerate(regions,1):
    name=f'P2-{si}-{j:03}';crop,angle=rectify(rgb[y:y+h,x:x+w],m);p=out/'pieces'/f'{name}.png';Image.fromarray(crop).save(p);rh,rw=crop.shape[:2];rows.append(dict(id=name,sheet=n,x=x,y=y,w=w,h=h,area=area,rect_w=rw,rect_h=rh,angle=round(angle,4),review=int(rw>180 or rw<10 or rh<25 or rh>1300),sha256=hashlib.sha256(p.read_bytes()).hexdigest()));draw.rectangle((x,y,x+w,y+h),outline='cyan',width=4);draw.text((x,y),str(j),fill='black',stroke_width=1,stroke_fill='white')
   v.thumbnail((1300,1000));views.append(v)
 with (out/'pieces.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 c=Image.new('RGB',(max(v.width for v in views),sum(v.height for v in views)),'white');y=0
 for v in views:c.paste(v,(0,y));y+=v.height
 c.save(out/'segments.jpg',quality=90); print('segmented',len(rows),'review',sum(x['review'] for x in rows),'width quantiles',np.percentile([x['rect_w'] for x in rows],[0,10,50,90,100]),'height quantiles',np.percentile([x['rect_h'] for x in rows],[0,10,50,90,100]));
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('src',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.src,a.out)
