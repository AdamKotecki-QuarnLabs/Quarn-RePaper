import unittest
import numpy as np
from archive_s10n import distinct,pair_schedule,bounded_pool,retain_roles
class TestArchive(unittest.TestCase):
 def setUp(self):
  self.n=64;self.a=np.arange(72).reshape(2,6,6);self.a[self.a>=64]=64
  self.b=distinct([np.roll(np.roll(self.a,i,axis=1),j,axis=2) for i in range(3) for j in range(4)])
  self.H=np.zeros((65,65))
 def test_schedule(self):
  a=pair_schedule(self.b[:4],64,False);b=pair_schedule(self.b,64,True)
  self.assertEqual(len(a),12);self.assertEqual(len(b),12)
  self.assertEqual(len(set(x for x,y in b)),12);self.assertEqual(len(set(y for x,y in b)),12)
  self.assertTrue(all(x!=y for x,y in b))
 def test_distinct_page_order(self):
  self.assertEqual(len(distinct([self.a,self.a[::-1]])),1)
 def test_bounded_budget(self):
  p,t,ds=bounded_pool(self.b[:4],64,self.H,self.H,False,cap=8)
  self.assertTrue(len(p)>4);self.assertTrue(all(x['proposed']<=8 for x in ds))
  self.assertTrue(all(sorted(z.flat)==sorted(self.a.flat) for z in p))
 def test_roles(self):
  sc=[dict(geometry=12-i,boundary=i,ocr=i,context=i,lexical=i) for i in range(12)]
  a=retain_roles(sc,self.b,64)
  self.assertEqual(a[:2],[0,11]);self.assertEqual(len(set(a)),3)
if __name__=='__main__':unittest.main()
