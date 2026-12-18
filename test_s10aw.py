import unittest
import numpy as np
from context_s10aw import geometry,offset,collision,desc
from evaluate_s10aw import select
class TestAW(unittest.TestCase):
 def test_closure(self):
  xy,other=geometry(0,2,4,6,(10,1),(0,20),(0,20),(10,1));self.assertEqual(xy[-1],other)
 def test_collision(self):
  m=[np.ones((10,10),bool) for _ in range(4)];self.assertEqual(collision(m,[0,1,2,3],[(0,0),(10,0),(0,10),(10,10)]),0.)
 def test_offset(self):
  a=np.ones((4,20));b=a.copy();a[1]=9;b[1]=0;self.assertEqual(offset(a,b,0,10),10)
 def test_desc_empty(self):
  self.assertEqual(desc(np.zeros((4,10)))[1],0)
 def test_distinct(self):
  h=[dict(j=2,base=.6,context=None),dict(j=3,base=.4,context={'value':1.}),dict(j=4,base=.5,context=None)]
  self.assertEqual([x['j'] for x in select(h,.5)],[3,4])
