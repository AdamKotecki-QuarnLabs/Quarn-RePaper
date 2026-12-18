import unittest
import numpy as np
from cycle_s10aa import bottom,support,permute,rankrows,evaluate
class CyclePhysical(unittest.TestCase):
    def test_exact_cycle(self):
        h=[100]*8;d=[99.5]*8
        short={0:[(5,1)],2:[(7,1)]};long={4:{6:(10,1)}}
        s,w=bottom(0,2,10,short,long,h,d)
        self.assertEqual(s,1);self.assertEqual(w[:3],[4,6,0.])
    def test_no_reuse(self):
        h=[100]*8;d=[99.5]*8
        short={0:[(3,1)],2:[(7,1)]};long={2:{6:(10,1)}}
        self.assertEqual(bottom(0,2,10,short,long,h,d),(0.,None))
    def test_mismatch_and_reverse(self):
        h=[100]*8;d=[99.5]*8
        short={3:[(7,1)],1:[(5,1)]};long={6:{4:(10,1)}}
        v,b,a=support(0,2,10,short,long,h,d)
        self.assertEqual(v,1);self.assertIsNone(b);self.assertEqual(a[:3],[6,4,0.])
        self.assertEqual(bottom(3,1,50,short,long,h,d),(0.,None))
    def test_rank_and_partial(self):
        p={'0':[dict(dst=2,lag=0,score=1,rank=1,support=0),dict(dst=4,lag=0,score=.8,rank=2,support=.5)]}
        r={0:[(4,0)]}
        a,_=evaluate(p,r,1)
        self.assertEqual(a['gained'],1);self.assertEqual(a['first'],1);self.assertEqual(a['top3'],1)
    def test_permutation_preserve_orientations(self):
        h=[100]*40;short={i:[(i^1,1)] for i in range(40)}
        v=permute(short,h,np.random.default_rng(42))
        self.assertEqual(v,short)
