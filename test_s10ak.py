import unittest
import numpy as np
from PIL import Image
from inventory_s10ak import components
from blind_s10ak import physical
from perturb_s10aj import feature
class S10akTests(unittest.TestCase):
 def test_pair_identity(self):self.assertEqual(physical(9,2),physical(3,8))
 def test_two_regions(self):
  a=np.zeros((400,400,3),np.uint8);a[:]=[255,0,180];a[30:130,30:60]=[240,240,240];a[200:300,250:290]=[255,255,255]
  pieces,titles=components(Image.fromarray(a));self.assertEqual(len(pieces),2);self.assertEqual(titles,0)
 def test_blank(self):
  a=np.zeros((200,200,3),np.uint8);a[:]=[255,0,180];self.assertEqual(components(Image.fromarray(a)),([],0))
 def test_strict_gate(self):
  a={'evidence':{'shifts':{'0':{'contour':.5}}}};self.assertFalse(feature(a,'contour')>feature(a,'contour'))
if __name__=='__main__':unittest.main()
