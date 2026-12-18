import unittest
import numpy as np
from local_s10f import geometry_dp,protected,shifted,edge_set
from chain_s10f import chains,partition
class LocalS10f(unittest.TestCase):
 def test_dp_recovers_rows(self):
  truth=np.arange(36).reshape(1,6,6);b=shifted(truth,[1,2,3,4,5,0])
  H=np.zeros((37,37));V=H.copy()
  for a,d,c in edge_set(truth,36):(H if d=='RIGHT' else V)[a,c]=1
  s=geometry_dp(b,H,V)
  self.assertTrue(np.array_equal(shifted(b,s),truth))
 def test_joint_lock(self):
  b=np.arange(36).reshape(1,6,6);H=np.zeros((37,37));V=H.copy()
  lock={(0,'DOWN',6)}
  s=protected(b,[1,1,0,0,0,0],lock,H,V)
  self.assertEqual(s,[1,1,0,0,0,0]);self.assertTrue(lock<=edge_set(shifted(b,s),36))
  s=protected(b,[1,0,0,0,0,0],lock,H,V);self.assertEqual(s,[0]*6)
 def test_chain_partition(self):
  ids=list('abcdefgh');p=[]
  for a,b in [('a','b'),('b','c'),('e','f')]:
   for i,d,j in [(a,'RIGHT',b),(b,'LEFT',a)]:
    p.append(dict(from_id=i,to_id=j,direction=d,accepted='1'))
  c=chains(ids,p);self.assertIn(['a','b','c'],c)
  H=np.zeros((9,9));V=H.copy()
  for i in range(8):
   for j in range(8):
    if i//4==j//4 and i!=j:H[i,j]=1
  txt={i:'metal crystal sample' if n<4 else 'wooden growth sample' for n,i in enumerate(ids)}
  pp=partition(ids,H,V,txt,c)
  self.assertEqual({frozenset(x) for x in pp},{frozenset(ids[:4]),frozenset(ids[4:])})
if __name__=='__main__':unittest.main()
