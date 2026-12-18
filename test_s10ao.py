import unittest,numpy as np
from rerank_s10ao import phase_score,seam,diverse,context,extract
class TestS10ao(unittest.TestCase):
 def test_phase_shift(self):
  self.assertAlmostEqual(phase_score(1,1,1,1,0,66),1);self.assertAlmostEqual(phase_score(1,1,1,1,33,66),0);self.assertAlmostEqual(phase_score(1,1,0,1,33,66),.5)
 def test_same_seam(self):
  x=np.zeros((2,3,100),'f');x[:,0]=1;x[:,1,30:50]=1;x[:,2]=np.gradient(x[:,1],axis=1);s,n=seam(x,x,np.array([0]),np.array([1]),np.array([0]),np.array([100,100]),54);self.assertAlmostEqual(s[0],1);self.assertEqual(n[0],100)
 def test_no_overlap(self):
  x=np.ones((2,3,100),'f');s,n=seam(x,x,np.array([0]),np.array([1]),np.array([100]),np.array([100,100]),54);self.assertEqual(s[0],0);self.assertEqual(n[0],0)
 def test_diverse(self):
  self.assertEqual([o['j'] for o in diverse([dict(j=2,lag=0,score=1),dict(j=3,lag=0,score=.9),dict(j=4,lag=0,score=.8)],3)],[2,4])
 def test_reuse(self):
  x=dict(j=2,lag=0,score=1);y=dict(j=1,lag=0,score=1);z=dict(j=4,lag=0,score=.9);local=[[],[],[y,z],[],[],[]];a=context(0,[x],local,np.ones(6),np.ones(6),np.ones(6)*100,66,54);self.assertEqual(a[0]['k'],4)
 def test_extract(self):
  a=np.full((100,40,4),255,np.uint8);f,p,c=extract(a,True,66);self.assertEqual(len(f[0]),100);self.assertEqual(c,0)
if __name__=='__main__':unittest.main()
