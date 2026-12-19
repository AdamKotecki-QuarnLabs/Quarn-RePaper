import unittest
import numpy as np
from geometry_s10bb4 import split,measure,intersection
class TestGeometry(unittest.TestCase):
    def test_interlock(self):
        m=np.ones((180,60),bool);(a,p),(b,q)=split(m,40)
        r=measure(a,b,p,q);self.assertLessEqual(r['geometry']['gap'],-39);self.assertFalse(r['old']);self.assertTrue(r['mask_collision']);self.assertEqual(r['collision'],0)
    def test_flat(self):
        m=np.ones((180,60),bool);(a,p),(b,q)=split(m,0);r=measure(a,b,p,q);self.assertTrue(r['old']);self.assertTrue(r['mask_collision'])
    def test_collision(self):
        a=np.ones((50,20),bool);self.assertEqual(intersection(a,a,(0,0),(0,0)),1);self.assertEqual(intersection(a,a,(0,0),(20,0)),0)
        self.assertAlmostEqual(intersection(a,a,(0,0),(0,49)),.02)
    def test_shift(self):
        m=np.ones((180,60),bool);(a,p),(b,q)=split(m,40)
        self.assertFalse(measure(a,b,p,(q[0],q[1]-30))['mask_collision'])
        self.assertFalse(measure(a,b,p,(q[0],q[1]+30))['mask_collision'])
if __name__=='__main__':unittest.main()
