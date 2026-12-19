import unittest
import cv2,numpy as np
from PIL import Image
from register_s10bb2 import ncc,shortlist,template,refine
from key_s10bb2 import in_group,pair
class TestReferenceFine(unittest.TestCase):
    def test_ncc_exact(self):
        rng=np.random.default_rng(42);r=rng.random((100,80),dtype=np.float32);v=r[23:47,12:29].copy();m=np.ones_like(v);m[:4,:3]=0;v*=m
        a=ncc(r,r*r,v,m);b=cv2.matchTemplate(r,v,cv2.TM_CCORR_NORMED,mask=m)
        self.assertLess(float(np.max(np.abs(a-b))),1e-5);self.assertEqual(cv2.minMaxLoc(a)[3],(12,23))
    def test_zero_ref(self):
        r=np.zeros((100,100),'f');v=np.ones((10,12),'f');self.assertEqual(float(ncc(r,r,v,v).max()),0.)
    def test_scale_dedup(self):
        r=dict(page=6,turn=0,x=100,y=100,score=.9)
        self.assertEqual(len(shortlist([r,dict(r,x=103,score=.8),dict(r,page=7)],10)),2)
    def test_group_bounds(self):
        cal={'6':{'groups':[{'bbox':[[100,100],[200,200]]}]}}
        a={'page':6,'x':150,'y':150};r={'agreement':True,'original':[a],'reconstructed':[a]}
        self.assertTrue(in_group(r,cal));self.assertFalse(in_group(dict(r,reconstructed=[dict(a,y=300)]),cal))
    def test_pair_geometry(self):
        def row(id,y):return {'id':id,'agreement':{'group':'p'},'original':[dict(x=100,y=y,turn=0,scale=.33)],'reconstructed':[dict(x=100,y=y,turn=0,scale=.33)]}
        im=Image.new('RGBA',(60,150),(255,255,255,255));a=row('a',100);b=row('b',149.5)
        r=pair(a,b,im,im);self.assertTrue(r['strict']);self.assertEqual(r['review'],'uncertain');self.assertIsNone(pair(b,a,im,im))
    def test_bad_pair(self):
        def row(id,x):return {'id':id,'agreement':{'group':'p'},'original':[dict(x=x,y=100,turn=0,scale=.33)],'reconstructed':[dict(x=x,y=100,turn=0,scale=.33)]}
        im=Image.new('RGBA',(60,150),(255,255,255,255));self.assertIsNone(pair(row('a',100),row('b',200),im,im))
if __name__=='__main__':unittest.main()
