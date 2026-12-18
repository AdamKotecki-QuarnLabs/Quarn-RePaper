import unittest
import numpy as np
from grow_s10ae import extensions,rank
class Fake:
    def __init__(self):self.m=[np.ones((10,10),bool) for _ in range(12)]
    def long(self,u,j,l):return 10
class TestS10ae(unittest.TestCase):
    def setUp(self):
        self.q=dict(ids=[0,2,4,6],score=1.,geometry=dict(pos=[[0,0],[10,0],[0,10],[10,10]],alternative=[10,10],collision=0.),recip=False)
        self.geo=Fake();self.h=[10]*12
    def test_extension(self):
        g=list(extensions(self.q,{2:[(8,0,1,1)]},{},self.geo,self.h))
        self.assertEqual(len(g),1);self.assertEqual(g[0]['ids'],[0,2,4,6,8]);self.assertEqual(g[0]['pos'][-1],(20,0));self.assertTrue(g[0]['strict'])
    def test_reject_same_physical(self):
        self.assertEqual(list(extensions(self.q,{2:[(5,0,1,1)]},{},self.geo,self.h)),[])
    def test_collision_other_route(self):
        self.q['geometry']['alternative']=[0,0]
        self.assertEqual(list(extensions(self.q,{6:[(8,0,1,1)]},{},self.geo,self.h)),[])
    def test_lower_extension(self):
        q=list(extensions(self.q,{6:[(8,0,1,4)]},{},self.geo,self.h))[0]
        self.assertEqual(q['anchor'],3);self.assertEqual(q['score'],1.5)
    def test_rank_diverse(self):
        g=[dict(ids=[0,2,4,6,8],score=3),dict(ids=[0,2,4,6,10],score=2),dict(ids=[0,12,4,6,8],score=1)]
        self.assertEqual([x['ids'][1] for x in rank(g)['0']['top']],[2,12,2])
if __name__=='__main__':unittest.main()
