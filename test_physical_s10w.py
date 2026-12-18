import unittest
from unittest.mock import patch
import numpy as np
from physical_s10w import expected, propose

class PhysicalS10w(unittest.TestCase):
    def test_key_orientation(self):
        self.assertEqual(expected([(1,1),(0,0),(3,0)]),{(1,3)})
        self.assertEqual(expected([(2,1),(1,1)]),{(1,2)})
    def test_mutual_margin(self):
        mat=np.zeros((6,6))
        # contact endpoint 1 of piece 0 with endpoint 0 of piece 1
        mat[0,2]=mat[3,1]=.9
        with patch('physical_s10w.scores',return_value={'shape':mat}):
            self.assertEqual(propose([(None,None)]*3,'shape',.35,.05),[(1,2,.9)])
            self.assertEqual(propose([(None,None)]*3,'shape',.95,.05),[])
    def test_ties_abstain(self):
        with patch('physical_s10w.scores',return_value={'shape':np.ones((6,6))}):
            self.assertEqual(propose([(None,None)]*3,'shape',.35,0),[])
