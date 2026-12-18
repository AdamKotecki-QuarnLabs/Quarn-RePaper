import unittest,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from context_s10ag import subset,sample,draw
def g(b,j,anchor=1):
 return dict(ids=[0,b,4,6,j],pos=[[0,0],[10,0],[0,20],[10,20],[20,0 if anchor==1 else 20]],anchor=anchor,score=1)
class TestS10ag(unittest.TestCase):
 def test_subset(self):
  r=g(2,8,3);self.assertEqual(subset(r),dict(ids=[6,8],pos=[[10,20],[20,20]]))
 def test_sampling_and_exclusion(self):
  pred={str(i):dict(new=[g(2,8),g(2,10),g(2,12)]) for i in range(20)}
  a,n=sample(pred,{0,1});self.assertEqual(n,18);self.assertEqual(len(a),12)
  self.assertTrue(all(x['root'] not in {0,1} for x in a.values()));self.assertEqual(sample(pred,{0,1})[0],a)
 def test_alternatives(self):
  pred={'0':dict(new=[g(2,8),g(2,9),g(2,10)]),'1':dict(new=[g(2,8),g(2,10),g(2,12)])}
  a,n=sample(pred,set());self.assertEqual(n,1);self.assertEqual(a['01']['root'],1)
  for m in a['01']['order'].values():self.assertEqual(set(m.values()),{0,1,2})
 def test_same_canvas(self):
  a,_=sample({'0':dict(new=[g(2,8),g(2,10),g(2,12)])},set())
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'pair').mkdir();(p/'context').mkdir()
   draw([np.full((20,10,4),255,np.uint8) for _ in range(13)],a['01'],p,'01')
   with Image.open(p/'pair/01.png') as x,Image.open(p/'context/01.png') as y:self.assertEqual(x.size,y.size)
if __name__=='__main__':unittest.main()
