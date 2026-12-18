import unittest
import numpy as np
from global_s10h import axis_rank,build_pool,ORD
from local_s10f import edge_set
from feedback_s10e import objective
from chain_s10h import cautious
class S10h(unittest.TestCase):
 def test_axis_recovers_both(self):
  truth=np.arange(36).reshape(1,6,6);b=truth[:,[4,5,0,1,3,2],:][:,:,[3,1,0,5,4,2]]
  H=np.zeros((37,37));V=H.copy()
  for a,d,c in edge_set(truth,36):(H if d=='RIGHT' else V)[a,c]=1
  self.assertTrue(np.array_equal(axis_rank(b,H,V)[0],truth))
 def test_exact_axis_score(self):
  rng=np.random.default_rng(42);b=np.arange(36).reshape(1,6,6);H=rng.random((37,37));V=rng.random((37,37))
  a=b[0];rr=max(V[a[r[:-1]],a[r[1:]]].sum() for r in ORD);cc=max(H[a.T[r[:-1]],a.T[r[1:]]].sum() for r in ORD)
  self.assertAlmostEqual(objective(axis_rank(b,H,V)[0],H,V),rr+cc)
 def test_locks(self):
  b=np.arange(36).reshape(1,6,6);rng=np.random.default_rng(42);H=rng.random((37,37));V=rng.random((37,37))
  locks={(0,'DOWN',6),(6,'RIGHT',7)}
  for z in axis_rank(b,H,V,locks):self.assertTrue(locks<=edge_set(z,36))
 def test_primary_retained(self):
  b=np.arange(36).reshape(1,6,6);H=np.zeros((37,37));p=build_pool([b],H,H,set(),1)
  self.assertTrue(np.array_equal(p[0],b));self.assertEqual(len(p),5)
 def test_cautious_no_evidence_no_extension(self):
  p=[]
  for a,d,b in [('a','RIGHT','b'),('b','LEFT','a')]:p.append(dict(from_id=a,to_id=b,direction=d,rank='1',accepted='0'))
  self.assertEqual(cautious(['a','b'],p,[]),[['a'],['b']])
if __name__=='__main__':unittest.main()
