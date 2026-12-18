import os,csv,cv2,numpy as np,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.DictReader(open(p/'blind/inventory.csv')))
os.environ['OMP_THREAD_LIMIT']='1'
def run(r):
 a=cv2.imread(str(p/'blind'/r['image']),0);m=cv2.imread(str(p/'blind'/r['mask']),0)
 a[m<128]=0
 out=[]
 for rot in (0,1):
  b=a[::-1,::-1] if rot else a
  b=cv2.copyMakeBorder(b,15,15,15,15,cv2.BORDER_CONSTANT,value=255)
  ret=subprocess.run(['tesseract','stdin','stdout','--psm','6','tsv'],input=cv2.imencode('.png',b)[1].tobytes(),capture_output=True)
  c=0.; words=[]
  for l in ret.stdout.decode().splitlines()[1:]:
   q=l.split('\t')
   if len(q)==12 and q[11].strip():
    cf=float(q[10]); c+=max(0,cf)*max(0,len(q[11])-1);words.append(q[11])
  out.append([c,' '.join(words)])
 return r['id'],int(out[1][0]>out[0][0]),out
with ThreadPoolExecutor(max_workers=8) as ex,open(p/'ocr_orientation.csv','w') as f:
 w=csv.writer(f);w.writerow(['id','ori','score0','score1','text0','text1'])
 for id,o,d in ex.map(run,rows):
  w.writerow([id,o,d[0][0],d[1][0],d[0][1],d[1][1]]);f.flush()
