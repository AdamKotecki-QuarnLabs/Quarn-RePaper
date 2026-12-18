import unittest
from beam_s09n import *
import test_s09m
class S09nTests(unittest.TestCase):
    def make(self):return test_s09m.S09mTests().make(.35)
    def test_candidate_budget(self):
        b=self.make();r,_=candidates(b,b.start(0),0,2,False)
        self.assertLessEqual(len(r),6)
        self.assertTrue(r)
        self.assertTrue(all(len(x['state'])==2 for x in r))
    def test_repair_keeps_root(self):
        b=self.make();r,_=candidates(b,b.start(0),0,2,False)
        r,m=candidates(b,r[:3],0,3,True)
        self.assertTrue(m)
        for x in r:self.assertIn((0,0,0),x['state'])
    def test_bonus_abstention(self):
        self.assertEqual(BONUS[0],0);self.assertLess(BONUS[1],0)
    def test_normalize(self):
        self.assertEqual(normalize([dict(state=[[0,0,0]],score=0,judge=3)]),[dict(state=((0,0,0),),score=0)])
if __name__=='__main__':unittest.main()
