import unittest,numpy as np,torch
from learn_s10ap import feat,extract,pad,split_for,infer,FEATURES
class TestS10ap(unittest.TestCase):
 def test_feat_exact(self):
  a=np.zeros((6,120),'f');a[0]=1;a[1:4,30:60]=1;a[4]=np.gradient(a[3]);a[5,20:24]=1;b,length=pad([a]);z,ok=feat(a,b,np.array([0]),np.array([0]),length,54);self.assertEqual(z.shape,(1,FEATURES));self.assertTrue(ok[0]);self.assertAlmostEqual(z[0,2],1)
 def test_no_overlap(self):
  a=np.ones((6,100),'f');b,l=pad([a]);f,ok=feat(a,b,np.array([0]),np.array([100]),l,54);self.assertFalse(ok[0]);self.assertTrue(np.all(np.isfinite(f)))
 def test_split_stable(self):self.assertEqual(split_for('P3-1-123'),split_for('P3-1-123'))
 def test_inference(self):
  model=torch.nn.Sequential(torch.nn.Linear(14,32),torch.nn.ReLU(),torch.nn.Linear(32,16),torch.nn.ReLU(),torch.nn.Linear(16,1));x=np.random.default_rng(42).normal(size=(5,14)).astype('f');m=dict(mu=[0]*14,sd=[1]*14,weights={k:v.detach().numpy().tolist() for k,v in model.state_dict().items()});np.testing.assert_allclose(infer(x,m),torch.sigmoid(model(torch.from_numpy(x))).detach().numpy().flatten(),rtol=1e-5)
 def test_extract(self):
  a=np.full((100,14,4),255,np.uint8);v=extract(a,True);self.assertEqual(v.shape,(6,100));self.assertTrue(np.all(v[0]==1))
if __name__=='__main__':unittest.main()
