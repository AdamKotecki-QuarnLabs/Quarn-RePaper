import unittest
import numpy as np
import torch
from membership_s10p import pairs,network,unit,diffmat
from partition_s10o import optimize,distance
class TestMembership(unittest.TestCase):
 def test_unordered_pairs(self):
  f=np.arange(4*4*2).reshape(4,4,2);x,(i,j)=pairs(f)
  self.assertEqual(len(x),6);self.assertTrue(np.all(i<j))
 def test_style_difference(self):
  a=np.array([1.,2.,4.]);d=diffmat(a)
  self.assertTrue(np.array_equal(d,d.T));self.assertEqual(d[0,2],3)
 def test_unit_zero(self):
  self.assertTrue(np.isfinite(unit(np.zeros((3,4)))).all())
 def test_network_output(self):
  torch.manual_seed(1);m=network(22).eval();x=torch.zeros((2,22))
  self.assertEqual(tuple(m(x).shape),(2,1));self.assertTrue(torch.isfinite(m(x)).all())
 def test_partition(self):
  a=np.r_[np.zeros(6,int),np.ones(6,int)];w=(a[:,None]==a[None,:]).astype(float);np.fill_diagonal(w,0)
  z=optimize(w,99,300)[0][1];self.assertEqual(distance(a,z),0)
if __name__=='__main__':unittest.main()
