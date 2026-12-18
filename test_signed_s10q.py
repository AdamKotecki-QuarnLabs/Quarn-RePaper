import unittest
import numpy as np
from PIL import Image,ImageDraw
from signed_s10q import duplicate,signed_optimize
from partition_s10o import cut,distance
class TestSigned(unittest.TestCase):
 def test_duplicate(self):
  a=Image.new('L',(180,240),255);d=ImageDraw.Draw(a);d.rectangle((20,30,70,50),fill=0);d.rectangle((80,100,100,150),fill=0)
  b=a.rotate(180);blank=Image.new('L',a.size,255)
  q=duplicate([a,b,blank]);self.assertGreater(q[0,1],.90);self.assertEqual(q[0,2],0);self.assertTrue(np.allclose(q,q.T));self.assertTrue(np.all(np.diag(q)==0))
 def test_signed(self):
  x=np.array([0,0,0,1,1,1]);w=np.where(x[:,None]==x[None,:],1.,-2.);np.fill_diagonal(w,0)
  cost,z=signed_optimize(w,99,300)[0];self.assertEqual(distance(z,x),0);self.assertAlmostEqual(cost,cut(x,w))
 def test_shift_constant(self):
  rng=np.random.default_rng(7);w=rng.normal(size=(6,6));w=(w+w.T)/2;np.fill_diagonal(w,0)
  x=np.array([0,1,1,0,0,1]);self.assertAlmostEqual(cut(x,w+3)-cut(x,w),27)
if __name__=='__main__':unittest.main()
