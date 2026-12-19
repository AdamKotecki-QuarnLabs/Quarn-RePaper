import unittest
import numpy as np
from short_edge_s10bb7 import maxcos,midrank,stats,edge,stroke_at,pose_scores

class TestShortEdge(unittest.TestCase):
    def test_cos_shift(self):
        v=np.zeros((3,2,20));v[0,1,7]=1;v[1,0,9]=1;v[2,0,16]=1
        a=maxcos(v);self.assertEqual(a[0,1],1);self.assertEqual(a[0,2],0)
    def test_no_wrap(self):
        v=np.zeros((2,2,20));v[0,1,0]=1;v[1,0,-1]=1
        self.assertEqual(maxcos(v)[0,1],0)
    def test_blank(self):
        self.assertTrue(np.all(maxcos(np.zeros((2,2,16)))==0))
    def test_ties(self):
        self.assertEqual(midrank(.5,[.9,.5,.5,.2]),3)
        self.assertEqual(stats([1,3,4])['top3'],2)
    def test_edge(self):
        im=np.ones((40,60,4),np.uint8)*230;m=np.ones((40,60),bool)
        im[30:38,20:30,:3]=20
        a,valid=edge(im,m,True);b,_=edge(im,m,False)
        self.assertTrue(valid.all());self.assertGreater(a.max(),0);self.assertEqual(b.max(),0)
    def test_stroke_offset_coverage(self):
        a=np.zeros(40);b=np.zeros(40);a[20]=1;b[15]=1;m=np.ones(40,bool)
        self.assertAlmostEqual(stroke_at((a,m),(b,m),5),35/40)
        self.assertEqual(stroke_at((a,m),(b,m),30),0)
    def test_blank_stroke(self):
        a=np.zeros(40);m=np.ones(40,bool);self.assertEqual(stroke_at((a,m),(a,m),0),0)
    def test_pose_grid(self):
        a=np.full((40,50,4),255,np.uint8);b=a.copy()
        p=pose_scores(a,b,0,40)
        # Rectangle has a flat loss for tangential shifts with coverage >= .60.
        self.assertEqual(p['geometry']['dx'],-12)
        self.assertEqual(p['geometry']['dy'],40)
        self.assertEqual(p['stroke']['geometry'],p['geometry']['geometry'])
if __name__=='__main__':unittest.main()
