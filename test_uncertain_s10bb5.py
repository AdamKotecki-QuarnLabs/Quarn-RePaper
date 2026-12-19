import unittest
import numpy as np
from uncertain_s10bb5 import signed_gap,core,loss,view_scores,candidate,rank,part,shape_distance
class TestUncertainty(unittest.TestCase):
    def test_exact_gap(self):
        a=np.ones((100,40),bool);b=a.copy();g,o=signed_gap(a,b,0,100)
        self.assertTrue(np.all(g==0));self.assertEqual(o,1)
    def test_no_horizontal_overlap(self):
        a=np.ones((100,40),bool);g,o=signed_gap(a,a,100,100)
        self.assertIsNone(g);self.assertEqual(o,0)
    def test_core_boundary(self):
        a=np.ones((100,40),bool);b=core(a)
        self.assertEqual(int(b.sum()),96*36);self.assertFalse(b[0,0])
    def test_loss_collision(self):
        a=np.ones((100,40),bool);c=core(a)
        self.assertLess(loss(a,a,c,c,0,100),loss(a,a,c,c,0,75))
    def test_uncertain_max(self):
        a=np.ones((100,40),bool);s=view_scores(a,a,0,106)
        self.assertGreaterEqual(s['max6'],s['nominal'])
        self.assertGreaterEqual(s['max6'],s['max3'])
    def test_midrank(self):
        self.assertEqual(rank(.5,[.9,.5,.5,.1]),3)
    def test_candidate_orientation_max(self):
        a=np.ones((100,40),bool);r=[dict(dx=0,dy=100),dict(dx=0,dy=100)]
        self.assertEqual(candidate(a,a,r,[0,1]),candidate(a,a,r,[0]))
    def test_partition(self):
        self.assertIn(part('x'),(0,1))
        self.assertEqual(part('x'),part('x'))
if __name__=='__main__':unittest.main()
