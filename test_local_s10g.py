import unittest,itertools
import numpy as np
from local_s10g import exact,permutations,select
from local_s10f import edge_set
from feedback_s10e import objective
from chain_s10g import extend
class S10g(unittest.TestCase):
 def test_deduplicate_holes(self):
  self.assertEqual(len(permutations([1,2,3,4,9,9])),360)
 def test_exact_general_permutation(self):
  truth=np.arange(36).reshape(1,6,6);b=truth.copy();b[0,2,[1,4]]=b[0,2,[4,1]]
  H=np.zeros((37,37));V=H.copy()
  for a,d,c in edge_set(truth,36):(H if d=='RIGHT' else V)[a,c]=1
  rows=[permutations(r) for r in b[0]]
  self.assertTrue(np.array_equal(exact(rows,H,V),truth))
  lock={(12,'RIGHT',16)}
  z=exact(rows,H,V,lock,b[0])
  self.assertTrue(lock<=edge_set(z,36))
  self.assertGreaterEqual(objective(z,H,V),objective(b,H,V))
 def test_exact_small_lattice_brute(self):
  rng=np.random.default_rng(42);b=np.arange(36).reshape(1,6,6);H=rng.random((37,37));V=rng.random((37,37))
  rows=[np.array([r,np.roll(r,1)]) for r in b[0]]
  score=max(objective(np.array(x)[None,:,:],H,V) for x in itertools.product(*rows))
  self.assertAlmostEqual(objective(exact(rows,H,V),H,V),score)
 def test_joint_semantic_lock(self):
  b=np.arange(36).reshape(1,6,6);p=b.copy();p[0,0]=np.roll(p[0,0],1)
  H=np.zeros((37,37));self.assertTrue(np.array_equal(select(b,p,{(0,'DOWN',6)},H,H),b))
 def test_extension(self):
  p=[]
  for a,b,rank,acc in [('a','b',1,'1'),('b','c',2,'0'),('c','a',3,'0'),('c','d',4,'0')]:
   for i,d,j in [(a,'RIGHT',b),(b,'LEFT',a)]:p.append(dict(from_id=i,to_id=j,direction=d,rank=str(rank),accepted=acc))
  self.assertEqual(extend(list('abcd'),p),[['a','b','c'],['d']])
if __name__=='__main__':unittest.main()
