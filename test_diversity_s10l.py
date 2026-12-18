import unittest
import numpy as np
from diversity_s10l import distances,diversified,cohesion,retain_new
class TestDiversity(unittest.TestCase):
 def test_page_order(self):
  a=np.arange(72).reshape(2,6,6)
  self.assertEqual(distances(a,a[::-1],72),(0.,0.))
 def test_shift_and_split(self):
  a=np.arange(72).reshape(2,6,6);b=np.roll(a,1,axis=2)
  self.assertEqual(distances(a,b,72),(1.,0.))
  b=a.copy();b[0,0],b[1,0]=a[1,0],a[0,0];self.assertAlmostEqual(distances(a,b,72)[1],12/72)
 def test_lexical(self):
  a=np.arange(72).reshape(2,6,6);s=np.repeat(np.eye(2),36,axis=0);s=s@s.T
  b=a.copy();b[0,0],b[1,0]=a[1,0],a[0,0];self.assertGreater(cohesion(a,s,72),cohesion(b,s,72))
 def test_budget(self):
  a=np.arange(72).reshape(2,6,6)
  boards=[np.roll(np.roll(a,r,axis=1),c,axis=2) for r in range(6) for c in range(6)]
  x=np.arange(len(boards));p=diversified(boards,a,x,x,x,x,72)
  self.assertEqual(len(set(p)),12);self.assertEqual(p[0],0)
  sc=[dict(geometry=i,boundary=i,ocr=i,context=i,lexical=i) for i in p]
  self.assertEqual(len(set(retain_new(sc,[boards[i] for i in p],72))),3)
if __name__=='__main__':unittest.main()
