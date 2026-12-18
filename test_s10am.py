import unittest,numpy as np
from search_s10am import peaks,physical_order,pool
from evaluate_s10am import hits
class S10amTests(unittest.TestCase):
 def test_peaks(self):
  z=np.array([[0,5,4,0,9,0,8,1,7]],float);s,p=peaks(z,np.arange(9),3,1);self.assertEqual(p.tolist(),[[4,6,8]]);self.assertEqual(s.tolist(),[[9,8,7]])
 def test_physical(self):self.assertEqual(physical_order(np.array([9,8,7,6,5,4]),0),[2,4])
 def test_pool_unique(self):
  b=list(range(2,102,2));l=list(range(62,202,2));c=list(range(92,242,2));v=pool((b,l,c),0);self.assertEqual(len(v),50);self.assertEqual(v[:30],b[:30]);self.assertEqual(len(set(x//2 for x in v)),50)
 def test_alt_turn(self):
  opts=[dict(dst='a',turn=0,lag=100,variants=[dict(turn=0,lags=[100,200]),dict(turn=1,lags=[10])])];self.assertEqual(hits(opts,'a',1,10,'one'),(False,False));self.assertEqual(hits(opts,'a',1,10,'both5'),(True,True));self.assertEqual(hits(opts,'a',0,200,'same3'),(True,True))
if __name__=='__main__':unittest.main()

from beam_s10am import beam
class BeamTests(unittest.TestCase):
 def test_no_physical_reuse(self):
  opts=[[(2,0,9),(3,2,8),(4,0,7)]]*6;states,_=beam(0,opts,depth=3,k=3);self.assertEqual(len(states),2)
  for ids,_,_ in states:self.assertEqual(len(ids),len(set(i//2 for i in ids)))
 def test_empty(self):
  states,v=beam(0,[[]]);self.assertEqual(states,[((0,),(),0.)]);self.assertEqual(v,0)
