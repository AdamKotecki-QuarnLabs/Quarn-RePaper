import unittest
from diversity_s10af import select,pair,stats
def g(b,j,anchor=1,score=1):return dict(ids=[0,b,4,6,j],anchor=anchor,score=score)
class TestS10af(unittest.TestCase):
    def setUp(self):self.rows=[g(2,8),g(2,8),g(2,10),g(12,14)]
    def test_leader_preserved(self):
        for m in ['first','new','joint','score']:self.assertIs(select(self.rows,m)[0],self.rows[0])
    def test_new(self):self.assertEqual(select(self.rows,'new'),[self.rows[0],self.rows[2],self.rows[3]])
    def test_joint(self):self.assertEqual(select(self.rows,'joint'),[self.rows[0],self.rows[3],self.rows[2]])
    def test_first(self):self.assertEqual(select(self.rows,'first'),[self.rows[0],self.rows[3],self.rows[1]])
    def test_pair_orientation(self):self.assertEqual(pair(g(2,8)),pair(g(9,3)))
    def test_empty(self):self.assertEqual(select([],'joint'),[])
    def test_unknown_not_failure(self):
        r=stats({'0':self.rows},lambda g:dict(first=False,new=False))
        self.assertEqual(r['new_roots'],0);self.assertNotIn('wrong',r)
if __name__=='__main__':unittest.main()
