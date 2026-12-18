import unittest
import numpy as np
from PIL import Image,ImageDraw
from retention_s10k import margins,boundary,pool,shortlist,retain,canonical
class S10k(unittest.TestCase):
 def test_margin_signal(self):
  im=Image.new('L',(180,240),255);d=ImageDraw.Draw(im);d.rectangle((45,25,130,200),fill=70)
  l,r,t,b=margins(im);self.assertGreater(l,.2);self.assertGreater(r,.2);self.assertGreater(t,.05);self.assertGreater(b,.1)
 def test_boundary_order(self):
  a=np.arange(36).reshape(1,6,6);F=np.zeros((37,4));F[a[:,:,0],0]=1;F[a[:,:,-1],1]=1;F[a[:,0,:],2]=1;F[a[:,-1,:],3]=1
  self.assertGreater(boundary(a,F),boundary(np.roll(a,1,axis=2),F))
 def test_pool_inventory_and_parent(self):
  a=np.arange(36).reshape(1,6,6);H=np.zeros((37,37));F=np.zeros((37,4));p=pool([a],H,H,F)
  self.assertEqual(len(p),36)
  self.assertTrue(all(sorted(z.flat)==sorted(a.flat) for z in p))
  ix,gs,bs=shortlist(p,a,H,H,F)
  self.assertEqual(len(ix),12);self.assertTrue(any(np.array_equal(p[i],a) for i in ix))
 def test_matched_distinct(self):
  sc=[dict(geometry=10-i,boundary=100 if i in (3,4) else 0,ocr=100 if i in (3,4) else 0) for i in range(12)]
  a,b=retain(sc);self.assertEqual(len(set(a)),3);self.assertEqual(len(set(b)),3);self.assertEqual(a[0],b[0]);self.assertTrue(set(a)!=set(b))
if __name__=='__main__':unittest.main()
