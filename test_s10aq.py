import unittest,numpy as np
from learn_s10aq import logit,relative_logit,damage,retrieval
from learn_s10ap import infer
class TestS10aq(unittest.TestCase):
 def test_logits(self):
  w={'0.weight':np.ones((2,14)).tolist(),'0.bias':[0,0],'2.weight':[[1,1]],'2.bias':[0],'4.weight':[[1]],'4.bias':[0]};m=dict(mu=[0]*14,sd=[1]*14,weights=w);x=np.ones((2,14),'f')*.1;np.testing.assert_allclose(1/(1+np.exp(-logit(x,m))),infer(x,m),rtol=1e-6)
 def test_relative(self):
  v=relative_logit(np.array([1.,2.,3.,100.]),np.array([True,True,True,False]));self.assertEqual(v[-1],0);self.assertLess(v[0],v[1]);self.assertAlmostEqual(v[1],.5);self.assertLess(v[1],v[2])
 def test_retrieval_ties(self):
  m=np.array([[True,True,False],[True,True,True]]);x=np.array([[1,0,9],[1,1,1]]);r=retrieval(x,m);self.assertEqual(r['top1'],1);self.assertEqual(r['top3'],2);self.assertAlmostEqual(r['mrr'],(1+1/3)/2)
 def test_damage(self):
  a=np.full((120,25,4),255,np.uint8);b=damage(a,True,np.random.default_rng(42));self.assertEqual(b.shape,a.shape);self.assertTrue(np.all(b[:,:20,3]==255));self.assertGreater((b[:,:,3]==0).sum(),0)
if __name__=='__main__':unittest.main()
