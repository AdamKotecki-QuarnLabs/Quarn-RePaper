import unittest
import numpy as np
from target_s10bb3 import normalized,scores,patch,windows,GRID
class TestTargetReference(unittest.TestCase):
    def test_exact_masked_match(self):
        rng=np.random.default_rng(42);v=rng.random((1,GRID[0]*GRID[1]),dtype=np.float32);m=np.ones_like(v)
        m[0,:20]=0;v*=m;p=np.vstack((v[0],rng.random(v.shape[1],dtype=np.float32)));c=np.ones_like(p)
        z=scores(v,m,p,c);self.assertAlmostEqual(float(z[0,0]),1,places=5);self.assertGreater(z[0,0],z[0,1])
    def test_paper_coverage(self):
        v=np.ones((1,448),dtype=np.float32);m=v.copy();p=v.copy();c=np.zeros_like(p)
        self.assertEqual(float(scores(v,m,p,c)[0,0]),-1)
    def test_empty_ink(self):
        im=np.full((150,60,4),255,dtype=np.uint8);self.assertIsNone(normalized(im))
    def test_window_directions(self):
        a={'original':[dict(x=100,y=100,scale=.33)]}
        above=windows(a,'original',(60,150),(20,50),-1);below=windows(a,'original',(60,150),(20,50),1)
        self.assertEqual(len(above),15);self.assertTrue(all(y<100 for x,y in above));self.assertTrue(all(y>100 for x,y in below))
    def test_patch_constant(self):
        r=np.ones((100,100),'f');p,m=patch((r,r),(50,50),20,50)
        self.assertEqual(len(p),448);self.assertTrue(np.allclose(p,1));self.assertTrue(np.allclose(m,1))
    def test_patch_outside(self):
        r=np.ones((100,100),'f');p,m=patch((r,r),(-20,50),20,50)
        self.assertEqual(float(m.max()),0)
    def test_interlocking_masks_overlap_boxes(self):
        from PIL import Image
        from key_s10ax import relation,mask_gap
        from evaluate_s10ax import strict
        a=np.full((150,60,4),255,dtype=np.uint8);b=a.copy()
        for x in range(60):
            cut=120+round(30*x/59)
            a[cut:,x,3]=0;b[:cut-120,x,3]=0
        ia,ib=Image.fromarray(a),Image.fromarray(b)
        ra=dict(x=100,y=100,scale=1);rb=dict(x=100,y=220,scale=1)
        self.assertEqual(relation(ra,rb,ia.size,ib.size)['gap'],-30)
        gap=mask_gap(ia,ib,ra,rb)
        self.assertTrue(strict({'mask_gap':[gap,gap]}))
if __name__=='__main__':unittest.main()
