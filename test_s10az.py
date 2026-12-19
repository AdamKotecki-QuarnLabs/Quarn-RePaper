import unittest
from merge_s10az import merge,label_match,old_order
from evaluate_s10ax import frozen
import numpy as np

class TestMerge(unittest.TestCase):
    def test_reserved_prefix_and_refill(self):
        a=[0,1,2,3,4,5];b=[0,1,6,7,8,9]
        r=merge([a,b],[3,3],6)
        self.assertEqual(r,[0,1,2,6,3,7])
        self.assertEqual(len(set(r)),6)
    def test_opposite_orientations_not_collapsed(self):
        self.assertEqual(merge([[2,3],[2,4]],[2,2],4),[2,3,4])
    def test_empty_active_lane_backfill(self):
        self.assertEqual(merge([[],list(range(8)),[99]],[3,2,0],5),list(range(5)))
    def test_no_inactive_lane_leak(self):
        self.assertEqual(merge([[0],[1,2,3]],[3,0],3),[0])
    def test_invalid_budget(self):
        with self.assertRaises(ValueError):merge([[1],[2]],[-1,4],3)
    def test_fixed_200(self):
        r=merge([list(range(200)),list(range(100,300))],[100,100])
        self.assertEqual(len(r),200)
        self.assertTrue(set(range(200)).issubset(r))
    def test_alignment_and_orientation(self):
        q={'dx':10,'dy':80}
        self.assertTrue(label_match([(3,5,40,.8)],3,q,.5)['aligned'])
        self.assertFalse(label_match([(2,5,40,.8)],3,q,.5)['aligned'])
        self.assertIsNone(label_match([(4,5,40,.8)],3,q,.5))

if __name__=='__main__':unittest.main()
