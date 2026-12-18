import unittest
from contrast_s09o import *
from eval_s09o import decision
import test_s09m
class Tests(unittest.TestCase):
    def make(self):return test_s09m.S09mTests().make(.35)
    def test_decision(self):
        self.assertEqual([decision(x,0) for x in ('A','B','T')],['top','alt','T'])
        self.assertEqual([decision(x,1) for x in ('A','B','T')],['alt','top','T'])
    def test_edge_difference_position(self):
        b=self.make();a={'state':((0,0,0),(2,70,10))};c={'state':((0,0,0),(2,70,11))}
        x,y=diff(b,a,c);self.assertEqual(len(x),1);self.assertEqual(len(y),1)
    def test_identical(self):
        b=self.make();a={'state':((0,0,0),(2,70,10))}
        self.assertEqual(diff(b,a,a),(set(),set()))
    def test_crop_actual_pixels(self):
        b=self.make();a={'state':((0,0,0),(2,70,10))}
        e=next(iter(edges(b,a)));im=crop(b,a,e)
        self.assertGreater(im.width,0);self.assertGreater(im.height,0)
        self.assertLessEqual(im.width,167)
if __name__=='__main__':unittest.main()
