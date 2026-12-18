import unittest
from pathlib import Path
import numpy as np
from rank_s09k import Geometry,short_neighbors,top_ranks
from edges_s09a import read
from eval_s09i import check
OUT=Path(__file__).parent/'docs/S09k'
class S09kTests(unittest.TestCase):
    def test_exact_rectangular_closure(self):
        im=np.zeros((200,97,4),np.uint8);im[:,15:85,3]=255
        g=Geometry([im]*4)
        dx,dy,xy=g.closure(0,1,2,3,0,0)
        self.assertEqual((dx,dy),(0,0))
        self.assertEqual(xy,((0,0),(70,0),(0,200),(70,200)))
        self.assertEqual(g.collision((0,1,2,3),xy),0.)
        self.assertGreater(g.overlapping(0,1,69,0),0.)
    def test_short_turn(self):
        a=short_neighbors([dict(src='1',dst='2',side='T',turn='1',side_rank='3')],4)
        self.assertEqual(a[1],[(2,3)])
    def test_ranks(self):
        x=np.array([[0,2,1],[1,0,2],[2,1,0]])
        np.testing.assert_array_equal(top_ranks(x),[[3,1,2],[2,3,1],[1,2,3]])
    def test_candidate_budget(self):
        base=read(OUT.parent/'S09e/auto.csv')
        for mode in ('baseline','geometry','no_geometry','permuted'):check(read(OUT/(mode+'.csv')),base)
    def test_counts(self):
        for r in read(OUT/'counts.csv'):
            self.assertEqual(int(r['closed']),int(r['accepted'])+int(r['collision']))
            self.assertLessEqual(int(r['closed']),int(r['cycles']))
    def test_summary(self):
        data=read(OUT/'directions.csv')
        for r in read(OUT/'metrics.csv'):
            hits=[x for x in data if x['mode']==r['mode'] and x['axis']=='X' and x['hit']=='1']
            self.assertEqual(len(hits),int(r['long_directions']))
            self.assertEqual(len({frozenset((x['src'],x['dst'])) for x in hits}),int(r['long_pairs']))
