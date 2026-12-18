import unittest,numpy as np
from segment_s10al import segment,rectify
from reference_s10al import agree
from evaluate_s10al import directions,compare
class TestS10al(unittest.TestCase):
 def test_segment(self):
  a=np.zeros((200,200,3),np.uint8);a[:]=[255,0,180];a[20:120,50:70]=[240,240,240];a[50:150,100:130]=[255,255,255];self.assertEqual(len(segment(a)),2)
 def test_rotation(self):
  a=np.zeros((100,100,3),np.uint8);m=np.zeros((100,100),np.uint8)
  for y in range(10,90):m[y,10+y//2:20+y//2]=1
  v,ang=rectify(a,m);self.assertLess(v.shape[1],20);self.assertGreater(v.shape[0],75)
 def test_reference(self):
  a=dict(x=100,y=100,turn=0,score=.7,margin=.1);b=dict(x=100*540/423,y=100*688/547,turn=0,score=.7,margin=.1);self.assertTrue(agree(a,b));b['turn']=1;self.assertFalse(agree(a,b))
 def test_reverse(self):
  a=dict(src='a',dst='b',src_turn=0,dst_turn=1,lag=100);self.assertEqual(directions([a],{'a':300,'b':250})[1],('b:0','a',1,50))
 def test_comparison(self):
  res=compare([('a:0','b',1,10)],{'a:0':[dict(dst='b',turn=1,lag=50)]});self.assertEqual(res['1'],{'identity':1,'aligned':0})
if __name__=='__main__':unittest.main()
