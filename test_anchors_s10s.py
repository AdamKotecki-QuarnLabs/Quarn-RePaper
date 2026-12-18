import unittest
import numpy as np
from PIL import Image,ImageDraw
from anchors_s10s import descriptor,edge_score,shifts,alignment,retain,logits
from feedback_s10e import valid
class TestAnchors(unittest.TestCase):
 def test_descriptor_blank(self):
  a=descriptor(Image.new('RGB',(180,240),'white'));self.assertTrue(np.all(np.isfinite(a)));self.assertEqual(a[5],1)
 def test_left_margin(self):
  im=Image.new('RGB',(180,240),'white');d=ImageDraw.Draw(im);d.rectangle((45,25,80,40),fill=(30,30,30));d.rectangle((45,75,80,90),fill=(30,30,30))
  a=descriptor(im);b=descriptor(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT));self.assertAlmostEqual(a[0],b[1])
 def test_alignment_preserved(self):
  b=np.stack([np.arange(36).reshape(6,6),np.arange(36,72).reshape(6,6)]);R=np.eye(72);R[np.arange(36),np.arange(36,72)]=1;R=R+R.T
  self.assertEqual(len(list(shifts(b))),36)
  for _,_,q in shifts(b):self.assertEqual(alignment(q,R),36)
 def test_no_lost_tiles(self):
  b=np.array([list(range(32))+[64]*4,list(range(32,64))+[64]*4]).reshape(2,6,6)
  for _,_,q in shifts(b):valid(q,64)
 def test_edge(self):
  b=np.zeros((2,6,6),int);F=np.array([[1.,2.,3.,4.]])
  self.assertEqual(edge_score(b,F),120)
 def test_retain_shift(self):
  o=[dict(parent=0,dy=0,dx=0,x=3),dict(parent=1,dy=0,dx=0,x=2),dict(parent=0,dy=1,dx=0,x=1)]
  self.assertEqual(len(retain(o,'x')),2)
if __name__=='__main__':unittest.main()
