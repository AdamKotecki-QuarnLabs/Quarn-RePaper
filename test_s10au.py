import unittest
import numpy as np
from router_s10au import allocate,profile_features
from evaluate_s10au import fit,predict,measure
class RouterTest(unittest.TestCase):
 def test_budget(self):
  a=[2,4,6,8,10,12];b=[3,9,13,15,17,19]
  for s in (0,.25,.5,.75,1):
   r=allocate(a,b,s,4);self.assertEqual(len(r),4);self.assertEqual(len({j//2 for j,l in r}),4);self.assertEqual(sum(l for j,l in r),int(np.ceil(4*s)))
 def test_no_fallback_pure(self):
  self.assertEqual(allocate([2],[4,6],0,3),[(2,0)])
 def test_prefix(self):
  self.assertEqual(allocate([2,4,6],[8,10,12],.5,4)[:2],allocate([2,4,6],[8,10,12],.5,2))
 def test_alignment_orientation(self):
  s=np.ones((2,6,3));d=np.zeros_like(s);self.assertEqual(measure([(2,0)],s,d,3,0,1),[1,0,0]);self.assertEqual(measure([(3,0)],s,d,3,0,1),[1,1,1])
 def test_empty_profile(self):
  self.assertTrue(np.all(np.isfinite(profile_features(np.zeros((15,100))))))
 def test_ridge(self):
  x=np.arange(20).reshape(10,2);y=x[:,0,None];m=fit(x,y);self.assertLess(predict(m,x)[0,0],predict(m,x)[-1,0])
