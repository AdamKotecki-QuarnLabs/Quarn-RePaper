import unittest,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from basket_s09t import expand,choices
class TestS09t(unittest.TestCase):
    def test_equal_budget_and_exclusion(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=np.zeros((10,20),dtype=np.uint8)
            for k in ['anchor']+[f'P{i:02d}' for i in range(1,16)]:Image.fromarray(a).save(root/f'{k}.png')
            self.assertEqual(len(expand(root,[['P01']],12)),12)
            beam=[['P01'],['P02'],['P03']]
            x=expand(root,beam,4);y=expand(root,beam,4,4)
            self.assertEqual(len(x),12);self.assertEqual(len(y),12)
            self.assertFalse(set(map(tuple,x))&set(map(tuple,y)))
            self.assertTrue(all(len(p)==len(set(p)) for p in x+y))
    def test_backtrack_expands_different_parents(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=np.zeros((10,20),dtype=np.uint8)
            for k in ['anchor']+[f'P{i:02d}' for i in range(1,16)]:Image.fromarray(a).save(root/f'{k}.png')
            active=[['P01','P02'],['P01','P03'],['P04','P03']]
            reserve=[['P05','P02'],['P06','P03'],['P07','P03']]
            self.assertFalse(set(map(tuple,expand(root,active,4,4)))&set(map(tuple,expand(root,reserve,4))))
