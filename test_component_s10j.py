import unittest,itertools
import numpy as np
from component_s10j import cycles,apply,aligned,optimize,balanced,score
from local_s10f import edge_set
class S10j(unittest.TestCase):
 def test_cycle_roundtrip(self):
  p=np.arange(36).reshape(1,6,6);q=p.copy();q[0,0,[0,1,2]]=p[0,0,[1,2,0]];q[0,1,[3,4]]=p[0,1,[4,3]]
  cc=cycles(p,q,36);self.assertEqual(len(cc),2)
  self.assertTrue(np.array_equal(apply(p,q,cc,range(len(cc))),q))
  for i in range(len(cc)):self.assertEqual(sorted(apply(p,q,cc,[i]).flat),sorted(p.flat))
 def test_holes(self):
  p=np.array(list(range(32))+[32]*4).reshape(1,6,6);q=np.roll(p,2,axis=2);cc=cycles(p,q,32)
  self.assertTrue(np.array_equal(apply(p,q,cc,range(len(cc))),q))
 def test_alignment(self):
  p=np.arange(72).reshape(2,6,6);self.assertTrue(np.array_equal(aligned(p,p[::-1]),p))
 def test_hard_soft(self):
  p=np.arange(36).reshape(1,6,6);q=p.copy();q[0,0,[0,1]]=q[0,0,[1,0]]
  cc=cycles(p,q,36);H=np.zeros((37,37));V=H.copy();H[1,0]=20
  lock={(0,'RIGHT',1)};a,s=optimize(p,q,cc,H,V,lock,'hard');self.assertTrue(np.array_equal(a,p))
  b,s=optimize(p,q,cc,H,V,lock,'soft');self.assertTrue(np.array_equal(b,q))
 def test_count(self):
  p=np.array(list(range(32))+[64]*4+list(range(32,64))+[64]*4).reshape(2,6,6);q=p.copy();q.ravel()[[0,68]]=q.ravel()[[68,0]];q.ravel()[[32,36]]=q.ravel()[[36,32]]
  cc=cycles(p,q,64);self.assertTrue(balanced(p,q,64));z=p.copy();z.ravel()[[0,68]]=z.ravel()[[68,0]];self.assertFalse(balanced(p,z,64))
  H=np.zeros((65,65));V=H.copy();z,s=optimize(p,q,cc,H,V,set(),'soft');self.assertTrue(balanced(p,z,64))
if __name__=='__main__':unittest.main()
