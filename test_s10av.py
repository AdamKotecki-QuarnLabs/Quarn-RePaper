import unittest
import numpy as np
from geometry_s10av import hypotheses,local
from evaluate_s10av import selections
class TestAV(unittest.TestCase):
 def test_budget(self):
  s=np.array([[9,8,7],[6,5,4]]);d=np.array([[0,10,20],[1,11,21]])
  self.assertEqual([x[0] for x in hypotheses(s,d,0,'single')],[0,0,0])
  self.assertEqual([x[0] for x in hypotheses(s,d,0,'two_orient')],[0,1,0])
  self.assertEqual([x[0] for x in hypotheses(s,d,0,'score3')],[0,0,0])
 def test_no_duplicates(self):
  s=np.ones((2,3));d=np.zeros((2,3));self.assertEqual(len(hypotheses(s,d,0,'two_orient')),2)
 def test_invalid(self):
  s=np.full((2,3),-np.inf);self.assertEqual(hypotheses(s,np.zeros_like(s),0,'score3'),[])
 def test_seam(self):
  a=np.ones((4,40));a[1]=np.arange(40)**2/40
  self.assertGreater(local(a,a,0,10)[0],local(a,a,10,10)[0])
  self.assertEqual(local(a,a,40,10),(0.,0.,0.))
 def test_selection(self):
  p=np.zeros((2,3,4));p[...,2]=[[1,.9,.8],[1,.9,.8]];f=np.zeros((2,3,3));f[:,1]=1
  rank,ix=selections(p,f,'seam');self.assertEqual(ix.tolist(),[1,1])
