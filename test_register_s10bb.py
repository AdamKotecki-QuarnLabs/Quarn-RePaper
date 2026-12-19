import unittest
import numpy as np
from register_s10bb import top,agree,candidates,DOWNSAMPLE
class TestReferencePilot(unittest.TestCase):
    def row(self,page=6,x=100,y=100,turn=0,score=.9,scale=.315):
        return dict(page=page,x=x,y=y,turn=turn,score=score,scale=scale)
    def test_scale_duplicates(self):
        rows=[self.row(),self.row(x=102,scale=.34,score=.89),self.row(x=200,score=.8)]
        self.assertEqual(len(top(rows)),2)
    def test_pages_distinct(self):
        self.assertEqual(len(top([self.row(),self.row(page=7)])),2)
    def test_turn_distinct(self):
        self.assertEqual(len(top([self.row(),self.row(turn=1)])),2)
    def test_agree(self):
        a=[self.row(),self.row(x=200,score=.7)]
        b=[self.row(x=104),self.row(x=300,score=.7)]
        self.assertEqual(agree(a,b)['group'],'P5-page1')
    def test_ambiguity(self):
        a=[self.row(),self.row(x=300,score=.88)]
        self.assertIsNone(agree(a,a))
    def test_no_other_page(self):
        a=[self.row(),self.row(x=200,score=.7)]
        b=[self.row(page=7),self.row(x=300,score=.7)]
        self.assertIsNone(agree(a,b))
    def test_no_wrong_turn(self):
        a=[self.row(),self.row(x=200,score=.7)]
        b=[self.row(turn=1),self.row(x=300,score=.7)]
        self.assertIsNone(agree(a,b))
    def test_no_displacement(self):
        a=[self.row(),self.row(x=200,score=.7)]
        b=[self.row(x=113),self.row(x=300,score=.7)]
        self.assertIsNone(agree(a,b))
    def test_mask_rejects_uncovered(self):
        rng=np.random.default_rng(42);im=np.full((150,60,4),255,np.uint8);im[...,1]=rng.integers(30,150,im.shape[:2],dtype=np.uint8)
        ref=(rng.random((100,100),dtype=np.float32),np.zeros((100,100),np.float32))
        self.assertEqual(candidates(im,ref,.4,0),[])
if __name__=='__main__':unittest.main()
