import unittest
from unittest.mock import patch
import numpy as np
from run_s07 import N,SHAPE
from pools_s08f import whole, similarities, assign, inputs, quality, descriptor
from run_s08f import encode, sources, collisions
from forms_s08f import groups, sheet
from ambiguity_s08f import signatures
from report_s08f import pair
from faces_s08d import reverse


class PoolTests(unittest.TestCase):
    def setUp(self):
        self.keys = np.arange(0,20*N,2).reshape(10,*SHAPE)
        self.x = np.random.default_rng(42).integers(256,size=(20*N,6,6),dtype=np.uint8)

    def test_grid(self):
        g = self.keys[0]
        self.assertTrue(np.array_equal(whole(self.x,g)[6:12,12:18],self.x[g[1,2]]))

    def test_white(self):
        self.assertFalse(descriptor(np.full(SHAPE,255)).any())

    def test_swap(self):
        m = similarities(self.x,self.keys)
        self.assertTrue(np.allclose(m,m.T))
        self.assertTrue(np.allclose(m,similarities(self.x,self.keys[:,:,::-1]^1)))
        self.assertTrue(np.allclose(np.diag(m),1))

    def test_no_self_pairs(self):
        self.assertEqual(quality(np.eye(5),np.arange(5)),0)
        self.assertEqual(quality(np.ones((5,5)),np.arange(5)),1)

    def test_plan_repeats(self):
        a = assign(np.eye(10),5,7)
        b = assign(np.eye(10),5,7)
        for k in a:
            np.testing.assert_array_equal(a[k],b[k])

    def test_bad_pool(self):
        with self.assertRaises(ValueError):
            assign(np.eye(9),1,100)

    def test_same_input_per_sheet(self):
        plans = assign(similarities(self.x,self.keys),201,100)
        mapping = {}
        for arm,k,ids,idx,gs in inputs(self.keys,201,100,plans):
            self.assertEqual(len(idx),1880)
            for i,g in zip(ids,gs):
                observed = {(r,c):(int(idx[t]),int(t%2)) for (r,c),t in np.ndenumerate(g) if t>=0}
                self.assertEqual(len(observed),188)
                mapping[arm,i] = observed
        for i in range(10):
            self.assertEqual(mapping["similar",i],mapping["random",i])

    def test_non_partition(self):
        with self.assertRaises(ValueError):
            list(inputs(self.keys,0,100,{"bad":np.zeros((2,5),int)}))

    def test_canonical(self):
        a = encode("0:0.1.2.0-1.3.4.0",[7,1])
        b = encode("0:0.3.4.1-1.1.2.1",[1,7])
        self.assertEqual(a,b)
        self.assertEqual(pair(a),(1,7))
        self.assertEqual(encode("1:0.1.2.1-1.3.4.1",[3,5]),"1:3.1.2.0-5.3.4.0")

    def test_templates(self):
        for name,plan in groups(100).items():
            self.assertEqual(sorted(plan.ravel()),list(range(25)))
            for g in plan:
                self.assertEqual(len(set(g//5)),5 if name=="mixed" else 1)

    def test_forms_differ(self):
        a = sheet(1,1,1)
        self.assertEqual(a.shape,(2200,1710))
        self.assertFalse(np.array_equal(a,sheet(1,1,0)))
        self.assertFalse(np.array_equal(a,sheet(1,2,1)))

    def test_duplicated_tile_both_views(self):
        x = self.x[:6].copy()
        x[4:6] = x[1::-1]
        f,n = signatures(x,{0:0,1:0,2:1})
        self.assertEqual(f((0,0,2)),"tile")
        self.assertEqual(n,2)
        self.assertEqual(collisions(x,[np.array([[0,2]]),np.array([[4]])]),2)

    def test_duplicate_edge(self):
        for axis in (0,1):
            x = self.x[:6].copy()
            if axis:
                x[4:6,-1] = x[:2,-1]
            else:
                x[4,:,-1] = x[0,:,-1]
                x[5,:,0] = x[1,:,0]
            f,n = signatures(x,{0:0,1:0,2:1})
            self.assertEqual(n,0)
            self.assertEqual(f((axis,0,2)),"line")
            self.assertEqual(f(reverse((axis,0,2))),"line")

    def test_single_side_not_duplicate(self):
        x = self.x[:6].copy()
        x[4] = x[0]
        f,n = signatures(x,{0:0,1:0,2:1})
        self.assertEqual(n,0)
        self.assertEqual(f((0,0,2)),"neither")

    def test_disjoint_source_blocks(self):
        def fake(archive,data,i,pct):
            x = np.concatenate([np.full(2*N,i+k) for k in (0,2)])
            return None,x,self.keys[:2]
        with patch("run_s08f.sample",side_effect=fake):
            for name,start,n in [("D3a",1,25),("D3b",51,25),("D2",1,10)]:
                x,gs = sources(None,name)
                self.assertEqual([x[g[0,0]] for g in gs],list(range(start,start+2*n,2)))


class TraceTests(unittest.TestCase):
    def test_reverse_columns(self):
        from trace_s08f import neighbour
        g = np.arange(12).reshape(2,6)[:,::2]
        self.assertEqual(neighbour(g,2,0,True),4)
        self.assertEqual(neighbour(g,3,0,True),1)
        self.assertEqual(neighbour(g,3,0,False),5)
        self.assertEqual(neighbour(g,3,1,True),9)
        self.assertIsNone(neighbour(g,4,0,True))

    def test_cost_is_s08(self):
        from trace_s08f import cost
        from assemble_s07 import edge_matrices
        x = np.random.default_rng(42).integers(256,size=(16,8,7),dtype=np.uint8)
        for axis,m in enumerate(edge_matrices(x)):
            for i,j in [(0,2),(4,7),(9,3),(15,12)]:
                self.assertEqual(cost(x,(axis,i,j)),m[i,j])
                self.assertEqual(cost(x,reverse((axis,i,j))),m[i,j])
