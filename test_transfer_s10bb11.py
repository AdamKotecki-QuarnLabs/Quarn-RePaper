import unittest
import numpy as np
from transfer_s10bb11 import arc_windows,chord,shape_matrix,edge_costs,greedy,refine,objective,fuse
from evaluate_s10bb11 import rank_metrics,layout_score
class TransferTests(unittest.TestCase):
    def test_ties(self):
        c=np.zeros((4,4));r=rank_metrics(c,[(0,1)],ks=(1,3))
        self.assertAlmostEqual(r['expected_hits']['top1'],1/3)
        self.assertEqual(r['expected_hits']['top3'],1)
        self.assertAlmostEqual(r['mrr'],(1+1/2+1/3)/3)
    def test_mask_self(self):
        c=np.array([[0,1,2],[1,0,2],[1,2,0]],float)
        self.assertEqual(rank_metrics(c,[(0,1)],ks=(1,))['expected_hits']['top1'],1)
    def test_arcs(self):
        c=np.array([[0,0],[0,100],[100,100],[100,0]])
        w=arc_windows(c)
        self.assertEqual(w.shape,(32,13,2))
        self.assertTrue(np.all(np.isfinite(chord(w))))
        self.assertTrue(np.allclose(shape_matrix([w,w[::-1]]),shape_matrix([w,w[::-1]]).T))
    def test_assembly_permutation(self):
        rng=np.random.default_rng(42);im=rng.integers(0,256,(6,4,3),dtype=np.uint8)
        H,V=edge_costs(im);g=greedy(H,V,rng,(2,3))
        self.assertEqual(sorted(g.flat),list(range(6)))
        f=refine(g,H,V,rng,100)
        self.assertLessEqual(objective(f,H,V),objective(g,H,V)+1e-10)
    def test_true_layout(self):
        H,V=edge_costs(np.zeros((6,4,3),np.uint8));g=np.arange(6).reshape(2,3)
        r=layout_score(g,g,H,V);self.assertEqual(r['total'],7);self.assertEqual(r['correct_positions'],6)
    def test_fusion_scale(self):
        a=np.array([[0,1,2],[2,0,1],[1,2,0]],float);b=a.T
        self.assertTrue(np.array_equal(fuse(a,b),fuse(a*10,b*3)))
