import unittest
import numpy as np
from beam_s09l import Beam
class S09lTests(unittest.TestCase):
    def make(self):
        im=[]
        for h in (200,200,220,220,240,240,260,260):
            a=np.zeros((h,97,4),np.uint8);a[:,14:84,3]=255;im.append(a)
        rows=[dict(src='1',dst='2',side='R',turn='0',lag='10',rank='1'),
              dict(src='2',dst='3',side='R',turn='0',lag='0',rank='2'),
              dict(src='2',dst='4',side='B',turn='0',lag='',rank='3')]
        return Beam(im,rows)
    def test_inverse_and_rotate(self):
        b=self.make()
        self.assertIn((2,70,10,'X'),b.edges[0])
        self.assertIn((0,-70,-10,'X'),b.edges[2])
        self.assertIn((3,-70,-30,'X'),b.edges[1])
    def test_exact_overlap(self):
        b=self.make();self.assertEqual(b.overlap(0,2,70,0),0)
        self.assertGreater(b.overlap(0,2,0,0),.9)
    def test_multiple_hypotheses(self):
        b=self.make();first=b.greedy(0,1,3)
        beam=b.greedy(0,3,3)
        self.assertEqual(len(first[-1]),1);self.assertEqual(len(beam[-1]),2)
        for r in beam[-1]:
            st=r['state'];self.assertEqual(len({i//2 for i,x,y in st}),len(st))
            self.assertIn((0,0,0),st)
            self.assertGreaterEqual(len(b.contacts(st)),len(st)-1)
    def test_no_invented_neighbors(self):
        b=self.make()
        for r in b.expand([b.start(0)[0]['state']]):
            self.assertEqual({i//2 for i,x,y in r['state']},{0,1})
