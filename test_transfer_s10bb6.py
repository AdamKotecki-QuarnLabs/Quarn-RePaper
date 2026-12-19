import unittest
import numpy as np
from transfer_s10bb6 import fractional,stroke_matrix,metrics,cues

class TestS10bb6(unittest.TestCase):
    def test_fractional_excludes_self(self):
        m=np.array([[999.,1,2],[3,999,1],[2,2,999]])
        np.testing.assert_array_equal(fractional(m),[[0,0,1],[1,0,0],[.5,.5,0]])
    def test_perfect_chain(self):
        m=np.array([[0,2,1],[1,0,2],[2,1,0]])
        r=metrics(m,[0,1,2],[0,1,2])
        self.assertEqual((r['top1'],r['chain_correct'],r['exact'],r['mrr']),(2,2,True,1))
    def test_midrank(self):
        r=metrics(np.zeros((4,4)),[0,2,1,3],[0,1,2,3])
        self.assertEqual(r['ranks'],[2,2,2]);self.assertEqual(r['top1'],0)
        self.assertEqual(r['chain_correct'],0)
    def test_wrong_direction(self):
        m=np.zeros((4,4));r=metrics(m,[3,2,1,0],[0,1,2,3])
        self.assertEqual(r['chain_correct'],0)
    def test_stroke_matching(self):
        x=np.zeros((3,2,200));x[0,1,80]=1;x[1,0,82]=1;x[2,0,140]=1
        m=stroke_matrix(x);self.assertAlmostEqual(m[0,1],1);self.assertAlmostEqual(m[0,2],0)
    def test_no_wrap(self):
        x=np.zeros((2,2,200));x[0,1,1]=1;x[1,0,198]=1
        self.assertAlmostEqual(stroke_matrix(x)[0,1],0)
    def test_blank(self):
        self.assertTrue(np.all(stroke_matrix(np.zeros((2,2,100)))==0))
    def test_image_cues(self):
        m=np.ones((500,40),bool);im=np.full((500,40,3),230,np.uint8)
        im[200:220,2:9]=30
        v,p=cues(im,m);self.assertGreater(v[0].max(),0);self.assertEqual(v[1].max(),0)
        np.testing.assert_allclose(p,230/255)

if __name__=='__main__': unittest.main()
