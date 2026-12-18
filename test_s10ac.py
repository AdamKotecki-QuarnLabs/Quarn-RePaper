import unittest
import numpy as np
from geometry_s10ac import overlap,long_offset,short_y,Geometry,metric
from cycle_s10ac import gates
class TestS10ac(unittest.TestCase):
    def test_overlap(self):
        a=np.ones((10,10),bool)
        self.assertAlmostEqual(overlap(a,a,9,0),.1)
        self.assertEqual(overlap(a,a,10,0),0)
        self.assertEqual(overlap(a,a,0,-10),0)
    def test_overlap_denominator(self):
        a=np.ones((10,10),bool);b=np.ones((2,2),bool)
        self.assertEqual(overlap(a,b,0,0),1)
    def test_long_offset(self):
        a=np.zeros((100,97),bool);b=a.copy()
        a[:,10:80]=True;b[:,7:77]=True
        self.assertEqual(long_offset(a,b,0),73)
        self.assertIsNone(long_offset(a,b,70))
    def test_short_tip(self):
        a=np.zeros((100,97),bool);b=a.copy()
        a[5:90,15:80]=True;b[8:95,15:80]=True
        self.assertEqual(short_y(a,b,0),82)
    def test_gates(self):
        self.assertEqual(gates(dict(dx=8,dy=16,collision=.01),True),(True,True,True,True,True))
        self.assertEqual(gates(dict(dx=9,dy=17,collision=.02),False),(True,False,False,True,False))
        self.assertEqual(gates(None,True),(True,False,False,False,False))
    def test_cycle(self):
        from unittest.mock import patch
        im=np.ones((100,97,4),np.uint8)*255
        with patch('color_s09e.profile',return_value=None):
            g=Geometry([im]*4)
        g.long=lambda a,b,l:97;g.short=lambda a,b:(0,100)
        q=g.cycle(0,1,0,2,3,0)
        self.assertEqual((q['dx'],q['dy'],q['collision']),(0,0,0))
if __name__=='__main__':unittest.main()
