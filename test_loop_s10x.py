import unittest
from loop_s10x import candidates, mutate, assess, select
class TestLocalPhysicalLoop(unittest.TestCase):
    def test_no_repeat_and_order(self):
        edges={0:[(2,7,1.,1),(4,9,.5,2)],2:[(1,0,9.,1),(4,8,2.,2)],4:[(2,3,1.,1)]}
        a=candidates(edges,0)
        self.assertEqual(a[0]['ids'],[0,2,4])
        self.assertEqual(len(a),2)
        self.assertEqual(a[0]['lags'],[7,8])
    def test_mutation_preserves_parent(self):
        p={'ids':[0,2,4],'lags':[1,2],'score':3}
        q={'ids':[0,2,6],'lags':[1,3],'score':2}
        r={'ids':[0,4,6],'lags':[1,3],'score':4}
        self.assertEqual(mutate([r,q,p],p),[p,q])
    def test_partial_key_and_tolerance(self):
        p={'ids':[0,2,4],'lags':[1,50],'score':3}
        self.assertEqual(assess(p,{0:[(2,1)]}),[1,0])
        self.assertEqual(assess(p,{0:[(2,1)],2:[(4,0)]}),[1,0])
        self.assertEqual(assess(p,{0:[(2,1),(3,2)],2:[(4,25)]}),[1,1])
    def test_abstention_falls_back_to_geometry(self):
        a={'score':2};b={'score':1}
        self.assertEqual(select({'01':{'A':a,'B':b}},{'01':{'choice':'NONE'}}),{'01':a})
