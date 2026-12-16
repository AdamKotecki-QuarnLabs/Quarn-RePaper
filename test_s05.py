import unittest
import json
import numpy as np
from run_s05 import truth, stats, ROOT
from solve_s05 import solve, candidate_mask, fits, consistent, assign
from control_s05 import verified_rhombi, groups


class JointTests(unittest.TestCase):
    def test_grid(self):
        y,m = truth(np.arange(16))
        self.assertEqual(y[:,0].tolist(),[-1,4])
        self.assertEqual(y[:,4].tolist(),[8,9])
        self.assertEqual(y[:,7].tolist(),[11,-1])
        self.assertEqual(m.nonzero()[0].tolist(),[2,6,10])
        self.assertEqual((y>=0).sum(),21)

    def test_perfect_anonymous_inputs(self):
        rng = np.random.default_rng(42)
        for n in (16,20,92,100):
            y,_ = truth(rng.permutation(n))
            s = rng.uniform(-9,-7,size=(2,n,n))
            for a in s:
                np.fill_diagonal(a,-np.inf)
            d,i = np.where(y>=0)
            s[d,i,y[d,i]] = 5
            for pred in solve(s,5).values():
                np.testing.assert_array_equal(pred,y)
            self.assertEqual(groups(y,y).tolist(),[n,1,0,n,n,n])

    def test_impossible_lists(self):
        s = np.zeros((2,12,12))
        for a in s:
            np.fill_diagonal(a,-np.inf)
        keep = candidate_mask(s,1)
        p = assign(s,keep)
        for a in p:
            self.assertEqual(sorted(a[a>=0]),[0,1])
        with self.assertRaises(ValueError):
            candidate_mask(s,12)

    def test_rhombus(self):
        p = np.full((2,8),-1)
        p[:,0] = [1,2]
        p[0,2] = p[1,1] = 3
        q = p.copy()
        q[0,3] = 4
        np.testing.assert_array_equal(verified_rhombi(q),p)
        q[0,2] = 5
        self.assertTrue((verified_rhombi(q)==-1).all())

    def test_geometry(self):
        self.assertFalse(fits([(0,0),(2,0)],2))
        self.assertTrue(fits([(0,0),(2,0)],3))
        p = np.full((2,12),-1)
        p[:,0] = 1
        self.assertEqual((consistent(p,np.ones((2,12,12)))>=0).sum(),1)
        p[1,0] = -1
        p[0,1] = 0
        self.assertEqual((consistent(p,np.ones((2,12,12)))>=0).sum(),1)

    def test_saved_accounting(self):
        data = json.loads((ROOT/"S05/results.json").read_text())
        extra = json.loads((ROOT/"S05/control.json").read_text())
        for g in ("D2","D3"):
            methods = data[g]["methods"]
            for row in methods.values():
                self.assertEqual(row["contacts"],row["hits"]+row["false"]+row["skipped"])
                self.assertEqual(row["hits"],methods["local"]["hits"]+row["fixed"]-row["spoiled"]-row["dropped"])
                self.assertEqual(row["valid"],row["all_hits"]+row["all_false"]-row["border_false"]+row["all_skipped"])
            self.assertEqual(extra[g]["unchanged_pages"],data[g]["pages"])
            for label in ("strict","geo"):
                self.assertEqual(extra[g][label]["hits"],methods[label+"30"]["all_hits"])
                self.assertLessEqual(extra[g][label+"4"]["hits"],extra[g][label]["hits"])
                self.assertLessEqual(extra[g][label+"4"]["errors"],extra[g][label]["errors"])
