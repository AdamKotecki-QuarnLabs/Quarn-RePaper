import unittest
from reciprocal_s10ab import rev,reciprocal,witnesses,predict,evaluate
class TestS10ab(unittest.TestCase):
    def setUp(self):
        self.h=[100]*8;self.d=[99.5]*8
        self.long={0:{2:(0,1)},4:{6:(0,1)},3:{1:(0,1)},7:{5:(0,1)}}
        self.short={0:{5:1},2:{7:1},5:{0:1},7:{2:1}}
    def test_reverse_involution(self):
        h=[100,100,150,150]
        self.assertEqual(rev(*rev(0,2,7,h),h),(0,2,7))
    def test_reciprocal(self):
        self.assertTrue(reciprocal(0,2,0,self.long,self.h))
        self.assertFalse(reciprocal(0,2,13,self.long,self.h))
    def test_full_witness(self):
        q=list(witnesses(0,2,0,self.short,self.long,self.h,self.d))
        self.assertEqual(q,[(4,6,1.,0.,True,True)])
    def test_short_nonreciprocal(self):
        del self.short[5]
        self.assertEqual(list(witnesses(0,2,0,self.short,self.long,self.h,self.d))[0][-2:],(True,False))
    def test_distinct(self):
        self.short[0]={3:1}
        self.assertEqual(list(witnesses(0,2,0,self.short,self.long,self.h,self.d)),[])
    def test_rank_protection(self):
        p={'0':[dict(dst=2,lag=0,score=1,rank=1,support=0),dict(dst=4,lag=0,score=.9,rank=2,support=.2)]}
        ref={0:[(4,0)]}
        self.assertEqual(evaluate(p,ref,1)['gained'],1)
        self.assertEqual(evaluate(p,ref,0)['first'],0)
if __name__=='__main__':unittest.main()
