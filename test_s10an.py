import unittest,numpy as np
from search_s10an import peaks,profiles,MIN_ROWS,SEP,TOLERANCE
from reference_s10an import agree
from evaluate_s10an import hit
from key_s10an import relation
from PIL import Image
class S10anTests(unittest.TestCase):
 def test_peaks(self):
  z=np.full((1,100),-5.);z[0,30]=5;z[0,35]=4;z[0,60]=3;z[0,80]=2;s,p=peaks(z,np.arange(100));self.assertEqual(p.tolist(),[[30,60,80]])
 def test_full_size(self):
  im=np.full((710,42,4),255,np.uint8);p=profiles(im,False);self.assertEqual(p.shape,(9,710));self.assertEqual(p[8].sum(),710-12)
 def test_min_overlap(self):self.assertEqual(MIN_ROWS,54);self.assertEqual(SEP,11);self.assertEqual(TOLERANCE,10)
 def test_hit_alternative(self):
  o=[dict(dst='a',turn=0,lag=20,variants=[dict(turn=0,lags=[20,0]),dict(turn=1,lags=[5])])];self.assertEqual(hit(o,'a',1,5,'one'),(False,False));self.assertEqual(hit(o,'a',1,5,'both5'),(True,True));self.assertEqual(hit(o,'a',0,10,'one'),(True,True));self.assertEqual(hit(o,'a',0,9,'one'),(True,False))
 def test_reference_agreement(self):
  a=[dict(x=100,y=80,turn=0,score=.9),dict(score=.7)];b=[dict(x=80,y=64,turn=0,score=.9),dict(score=.7)];groups=[dict(matrix=[[.8,0,0],[0,.8,0]],bbox=[[70,40],[120,100]])];self.assertIsNotNone(agree(a,b,groups));b[0]['turn']=1;self.assertIsNone(agree(a,b,groups));b[0]['turn']=0;b[0]['x']=200;self.assertIsNone(agree(a,b,groups))
 def test_geometry(self):
  im=Image.new('RGBA',(40,200));a=dict(x=100,y=100,scale=.3);b=dict(x=112,y=110,scale=.3);g,h,l=relation(a,b,im,im,.3);self.assertAlmostEqual(g,0);self.assertAlmostEqual(h,50);self.assertAlmostEqual(l,100/3)
if __name__=='__main__':unittest.main()
