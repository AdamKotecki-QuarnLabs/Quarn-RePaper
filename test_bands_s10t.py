import unittest,tempfile,subprocess,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from bands_s10t import cues,band_score
from feedback_s10e import valid
class TestBands(unittest.TestCase):
 def test_missing_blank_neutral(self):
  a=Image.new('RGB',(180,240),'white');d=ImageDraw.Draw(a);d.rectangle((20,30,150,40),fill=(30,30,30));d.rectangle((20,90,150,98),fill=(30,30,30))
  blank=Image.new('RGB',a.size,'white')
  F,P,r=cues({0:a,1:a,2:blank},3);self.assertEqual(r.tolist(),[True,True,False]);self.assertAlmostEqual(P[0,1],1);self.assertTrue(np.all(P[2:]==0));self.assertTrue(np.all(F[2:]==0))
 def test_nonlocal(self):
  b=np.arange(72).reshape(2,6,6);P=np.zeros((72,72));P[0,1]=1;P[0,2]=2
  self.assertEqual(band_score(b,P),2)
 @unittest.skipUnless(shutil.which('g++'),'compiler unavailable')
 def test_native_invariants_and_zero_ablation(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);exe=p/'bands';subprocess.run(['g++','-O2','-std=c++17',str(Path(__file__).with_name('bands_s10t.cpp')),'-o',str(exe)],check=True,capture_output=True)
   outs=[]
   for arm in range(3):
    with (p/'input').open('w') as f:
     f.write(f'64 61421 100 {arm}\n')
     a=np.zeros((65,65));a[0,1]=2
     for m in (a,a,np.zeros_like(a),np.zeros((65,4)),np.zeros_like(a)):np.savetxt(f,m)
    subprocess.run([str(exe),str(p/'input'),str(p/'out')],check=True)
    s=(p/'out').read_text();outs.append(s);lines=s.splitlines()
    self.assertEqual(sum(l.startswith('raw ') for l in lines),36);self.assertEqual(sum(l.startswith('beam 2 ') for l in lines),3)
    for l in lines:
     kind,r,k,v,g,a,bor,band,score,*xs=l.split();valid(np.array(xs,int).reshape(2,6,6),64);self.assertAlmostEqual(float(g),float(score))
   self.assertEqual(outs[0],outs[1]);self.assertEqual(outs[0],outs[2])
if __name__=='__main__':unittest.main()
