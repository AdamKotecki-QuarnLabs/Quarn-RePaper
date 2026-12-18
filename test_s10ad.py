import unittest
import numpy as np
from groups_s10ad import fit,LINKS,max_collision,rank,join
class TestS10ad(unittest.TestCase):
    def test_exact_grid(self):
        p=np.array([[0,0],[70,0],[140,0],[0,100],[70,100],[140,100]])
        offsets=[p[j]-p[i] for i,j in LINKS]
        q,r=fit(offsets);self.assertEqual(q,p.tolist());self.assertEqual(r,[0,0])
    def test_inconsistent_grid(self):
        p=np.array([[0,0],[70,0],[140,0],[0,100],[70,100],[140,100]])
        offsets=np.array([p[j]-p[i] for i,j in LINKS]);offsets[3,0]+=12
        q,r=fit(offsets);self.assertGreater(r[0],0);self.assertLess(r[0],12)
    def test_non_neighbour_collision(self):
        masks=[np.ones((10,10),bool) for _ in range(6)]
        self.assertEqual(max_collision(masks,list(range(6)),[[i*10,0] for i in range(6)]),0)
        self.assertEqual(max_collision(masks,list(range(6)),[[0,0],[10,0],[20,0],[30,0],[40,0],[0,0]]),1)
    def test_rank_diversity(self):
        g=[dict(ids=[0,2,4,6,8,10],score=5,global_=True),dict(ids=[0,3,4,6,8,10],score=4,global_=True),dict(ids=[0,12,4,6,8,10],score=3,global_=True),dict(ids=[0,14,4,6,8,10],score=2,global_=False)]
        self.assertEqual([x['ids'][1] for x in rank(g)['0']['top']],[2,12,3])
    def test_repeated_piece(self):
        c=[dict(ids=[0,2,4,6],score=1,loose=False,recip=False),dict(ids=[2,1,6,8],score=1,loose=False,recip=False)]
        self.assertEqual(join(c,None,{}),[])
    def test_join_graph_without_local(self):
        c=[dict(ids=[0,2,4,6],score=1,loose=False,recip=False),dict(ids=[2,8,6,10],score=1,loose=False,recip=False)]
        self.assertEqual(join(c,None,{})[0]['ids'],[0,2,8,4,6,10])
if __name__=='__main__':unittest.main()
