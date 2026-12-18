import unittest,numpy as np
from perturb_s10aj import score,measure,correlation,feature,side
class TestS10aj(unittest.TestCase):
 def setUp(self):
  t=np.arange(360);s=np.exp(-((t-170)/8)**2);self.a=(np.ones(len(t),bool),np.sin(t/15),s,s)
 def test_exact(self):
  r=score(self.a,self.a,0);self.assertAlmostEqual(r['line'],1);self.assertAlmostEqual(r['ink'],1);self.assertAlmostEqual(r['contour'],1)
 def test_shift(self):
  r=measure(self.a,self.a,0);self.assertGreater(r['margin']['ink'],.9)
 def test_short(self):self.assertIsNone(score(self.a,self.a,280))
 def test_flat(self):self.assertEqual(correlation(np.ones(100),np.ones(100)),0)
 def test_profile(self):
  a=np.zeros((120,97,4),np.uint8);a[:,14:80]=[90,200,230,255];l=side(a,False);r=side(a,True)
  self.assertTrue(l[0].all());self.assertEqual(l[1][0],14);self.assertEqual(r[1][0],79)
 def test_missing(self):self.assertEqual(feature(dict(evidence=None,rank=1),'ink'),-1e9)
if __name__=='__main__':unittest.main()
