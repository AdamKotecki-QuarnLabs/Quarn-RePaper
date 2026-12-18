import unittest
from beam_s09m import *
import test_s09l
class S09mTests(unittest.TestCase):
    def make(self,h=0):
        b=test_s09l.S09lTests().make()
        return Search(b.img,[dict(src='1',dst='2',side='R',turn='0',lag='10',rank='1'),
              dict(src='2',dst='3',side='R',turn='0',lag='0',rank='2'),
              dict(src='2',dst='4',side='B',turn='0',lag='',rank='3')],h)
    def test_trim_bridge(self):
        b=self.make(); st=((0,0,0),(2,70,10),(4,140,10))
        self.assertEqual(b.trim(st,0,2),((0,0,0),))
    def test_trim_leaf(self):
        b=self.make(); st=((0,0,0),(2,70,10),(4,140,10))
        self.assertEqual(b.trim(st,0,4),st[:2])
    def test_horizontal_bonus(self):
        b=self.make(.35);st=((0,0,0),(2,70,10))
        self.assertAlmostEqual(b.score(st),1.35)
    def test_repair_invariants(self):
        b=self.make();hs=b.search(0,3,True)
        self.assertTrue(b.moves)
        for group in hs:
            for r in group:
                st=r['state'];self.assertIn((0,0,0),st)
                self.assertEqual(len(st),len({i//2 for i,x,y in st}))
                for i,x,y in st:
                    for j,u,v in st:
                        if i<j:self.assertLessEqual(b.overlap(i,j,u-x,v-y),.01)
    def test_pool_unique(self):
        r=[dict(src='1',dst=str(i),rank=str(i-1) if i<=6 else '0',side_rank=str(i),score='2',side='R',turn='0') for i in range(2,14)]
        r.append(dict(r[-1],side='L'))
        p=pool(r,10)
        self.assertEqual(len(p),10)
        self.assertEqual(len({x['dst'] for x in p}),10)
if __name__=='__main__':unittest.main()
