import unittest
import numpy as np
from partition_s10o import cut,distance,canon_part,optimize,select_partitions
class TestPartition(unittest.TestCase):
 def test_delta(self):
  r=np.random.default_rng(42);W=r.random((8,8));W=(W+W.T)/2;np.fill_diagonal(W,0);x=np.r_[np.zeros(4,int),np.ones(4,int)];s=2*x-1;h=W@s;i,j=2,5
  z=x.copy();z[i]^=1;z[j]^=1
  self.assertAlmostEqual(cut(z,W)-cut(x,W),s[i]*h[i]+s[j]*h[j]+2*W[i,j])
 def test_known_clusters(self):
  n=12;x=np.r_[np.zeros(6,int),np.ones(6,int)];W=(x[:,None]==x[None,:]).astype(float);np.fill_diagonal(W,0)
  a=optimize(W,44,300)[0][1];self.assertEqual(distance(a,x),0);self.assertEqual(sum(a),6)
 def test_quotient_labels(self):
  x=np.array([1,1,0,0]);self.assertEqual(distance(x,1-x),0);self.assertEqual(canon_part(x)[0],0)
 def test_fixed_inventory(self):
  W=np.ones((12,12));np.fill_diagonal(W,0)
  cc,meta=select_partitions([W,W,W]);self.assertEqual(len(cc),3)
  self.assertTrue(all(sum(x)==6 for x in cc))
if __name__=='__main__':unittest.main()
