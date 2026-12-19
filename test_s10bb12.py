import unittest
import numpy as np
from group_s10bb12 import proposal,optimize,ARMS
from transfer_s10bb11 import edge_costs,objective
from pose_audit_s10bb12 import fit,residual,strict_split,collision
class GroupTests(unittest.TestCase):
    def test_permutation(self):
        g=np.arange(35).reshape(5,7);r=np.random.default_rng(42)
        for k in ('single','group'):
            for _ in range(100):self.assertEqual(sorted(proposal(g,r,k).flat),list(range(g.size)))
    def test_same_budget(self):
        r=np.random.default_rng(42);g=np.arange(12).reshape(3,4)
        H,V=edge_costs(r.integers(0,256,(12,10,8),dtype=np.uint8))
        for k in ARMS:
            q,m=optimize(g,H,V,42,k,50)
            self.assertEqual(m['evaluations'],50)
            self.assertLessEqual(objective(q,H,V),objective(g,H,V)+1e-12)
            self.assertEqual(sorted(q.flat),list(range(g.size)))
class PoseTests(unittest.TestCase):
    def test_rigid(self):
        a=np.array([[0,0],[1,0],[0,2],[4,2]],float);b=a@np.array([[0,1],[-1,0]])+[4,3]
        T,s=fit(a,b);self.assertAlmostEqual(s,1);self.assertLess(residual(T,a,b).max(),1e-10)
    def test_similarity(self):
        a=np.array([[0,0],[1,0],[0,2],[4,2]],float);b=1.5*a@np.array([[0,1],[-1,0]])+[4,3]
        T,s=fit(a,b,True);self.assertAlmostEqual(s,1.5);self.assertLess(residual(T,a,b).max(),1e-10)
    def test_degenerate(self):
        with self.assertRaises(ValueError):fit(np.zeros((10,2)),np.zeros((10,2)))
    def test_disjoint_indices(self):
        a=np.arange(100);b=a//2;t,v=strict_split(a,b)
        self.assertFalse(set(a[t])&set(a[v]));self.assertFalse(set(b[t])&set(b[v]));self.assertTrue(v.any())
    def test_collision(self):
        a=np.ones((10,10),bool);T=np.array([[1,0,10],[0,1,0]],float)
        self.assertEqual(collision(T,1,a,a),0)
        T[0,2]=5;self.assertAlmostEqual(collision(T,1,a,a),.5)
