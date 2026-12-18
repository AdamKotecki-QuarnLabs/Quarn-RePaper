import unittest
import numpy as np
from recombine_s10m import transplant,crossover,make_pool,shortlist_new
from component_s10j import balanced
class TestRecombine(unittest.TestCase):
 def setUp(self):
  self.n=64;self.a=np.arange(72).reshape(2,6,6);self.a[self.a>=64]=64
  self.b=np.roll(self.a,1,axis=2);self.H=np.zeros((65,65))
 def test_block_donor_and_inventory(self):
  slots=np.arange(6)
  z=transplant(self.a,self.b,slots,self.n)
  self.assertEqual(sorted(z.flat),sorted(self.a.flat));self.assertTrue(np.array_equal(z.ravel()[slots],self.b.ravel()[slots]))
 def test_blank_swap(self):
  q=self.a.copy();q.flat[0],q.flat[64]=q.flat[64],q.flat[0]
  z=transplant(self.a,q,[0,64],64);self.assertEqual(z.flat[0],64);self.assertEqual(z.flat[64],0)
 def test_pool_balanced(self):
  out=crossover(self.a,self.b,self.n,self.H,self.H)
  self.assertTrue(out)
  for z,tag in out:
   self.assertTrue(balanced(self.a,z,self.n));self.assertEqual(sorted(z.flat),sorted(self.a.flat))
 def test_shortlist(self):
  p,tag=make_pool(self.a,[self.b],self.n,self.H,self.H)
  x=np.arange(len(p));s=shortlist_new(p,tag,self.a,[self.b],x,x,x,x,x*0,self.n)
  self.assertEqual(len(set(s)),12);self.assertEqual(s[:2],[0,1])
if __name__=='__main__':unittest.main()
