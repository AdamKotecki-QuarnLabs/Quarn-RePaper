import unittest
import numpy as np
from evaluate_s10ax import frozen,strict,reverse,metrics
from key_s10ax import mask_gap
from PIL import Image

class TestVerticalAudit(unittest.TestCase):
    def test_strict(self):
        r={'mask_gap':[{'median':0,'q10':-10,'q90':20}]*2}
        self.assertTrue(strict(r));r['mask_gap'][1]=None;self.assertFalse(strict(r))
    def test_reverse_twice(self):
        r=dict(src='a',dst='b',src_turn=1,dst_turn=0,dx=7,dy=90)
        w={'a':22,'b':28};h={'a':95,'b':105}
        self.assertEqual(reverse(reverse(r,w,h),w,h),r)
    def test_mask_gap(self):
        a=Image.new('RGBA',(30,80),'white')
        b=Image.new('RGBA',(30,80),'white')
        self.assertAlmostEqual(mask_gap(a,b,{'x':15,'y':40,'scale':1},{'x':15,'y':120,'scale':1})['median'],0)
    def test_frozen_profile(self):
        ns=frozen();a=np.full((30,80,4),255,np.uint8)
        p=ns['profile'](a,True);self.assertEqual(p.shape,(4,30))
        self.assertEqual(ns['offset'](p,ns['profile'](a,False),0,8),80)
    def test_metrics_requires_orientation_and_alignment(self):
        r=dict(baseline=dict(rank=1,orientation=False,aligned=False),wide=dict(rank=7,orientation=True,aligned=True),descriptor_oriented_rank=50)
        m=metrics([r]);self.assertEqual(m['base4'],dict(id=1,orientation=0,aligned=0));self.assertEqual(m['wide12']['aligned'],1)
if __name__=='__main__':unittest.main()
