import unittest
import numpy as np
from propose_s09v import features,allocate
class TestS09v(unittest.TestCase):
    def test_features_identical_blank(self):
        a=np.full((24,32),255,np.uint8)
        self.assertEqual(features(a,a),(0.,0.,0.))
    def test_consistent_ink(self):
        a=np.full((24,32),255,np.uint8);a[5:10,:]=0;b=255-a
        self.assertLess(features(a,a)[0],features(a,b)[0])
        self.assertLess(features(a,a)[2],features(a,b)[2])
    def test_allocation(self):
        ids=[f'P{i:02}' for i in range(20)];p=[[x] for x in ids[:3]]
        c={(a,b):(.1,.2,.3) for a in ['anchor']+ids for b in ids if a!=b}
        for parents in [[[]],p]:
            opts=allocate(parents,ids,c,0)
            self.assertEqual(len(opts),12)
            self.assertEqual(len({tuple(x) for x in opts}),12)
            self.assertTrue(all(len(x)==len(set(x)) for x in opts))
            if len(parents)>1:
                self.assertTrue(all(any(x[:-1]==parent for x in opts) for parent in parents))
            self.assertEqual(opts,allocate(parents,ids,c,0))
