import unittest,tempfile,subprocess,shutil
from pathlib import Path
import numpy as np
from coupled_s10r import pair_candidates
from feedback_s10e import valid
class TestCoupled(unittest.TestCase):
 def test_candidate_matching(self):
  d=np.zeros((4,4));d[0,1]=d[1,0]=.9;d[0,2]=d[2,0]=.8;d[2,3]=d[3,2]=.7
  self.assertEqual(pair_candidates(d),[(0,1),(2,3)])
 def test_empty(self):
  self.assertEqual(pair_candidates(np.zeros((5,5))),[])
 @unittest.skipUnless(shutil.which('g++'),'compiler unavailable')
 def test_native_invariants(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);exe=p/'coupled';subprocess.run(['g++','-O2','-std=c++17',str(Path(__file__).with_name('coupled_s10r.cpp')),'-o',str(exe)],check=True,capture_output=True)
   for arm in range(3):
    with (p/'input').open('w') as f:
     f.write(f'64 61381 100 {arm}\n')
     a=np.zeros((65,65));d=a.copy();d[0,1]=d[1,0]=1
     for m in (a,a,d):np.savetxt(f,m)
     f.write('1\n0 1\n')
    subprocess.run([str(exe),str(p/'input'),str(p/'output')],check=True)
    lines=(p/'output').read_text().splitlines();self.assertEqual(sum(l.startswith('raw ') for l in lines),36)
    for l in lines:
     kind,r,k,v,g,geom,align,score,*xs=l.split();b=np.array(xs,int).reshape(2,6,6);valid(b,64)
     expect=12*float(align) if arm else 0
     self.assertAlmostEqual(float(score),expect)
    self.assertEqual(sum(l.startswith('beam 2 ') for l in lines),3)
if __name__=='__main__':unittest.main()
