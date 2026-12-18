import unittest,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from budget_s09u import select,ARMS,QUOTAS
class TestS09u(unittest.TestCase):
    def test_equal_budgets_and_nonrepeat(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=np.zeros((10,20),dtype=np.uint8)
            for k in ['anchor']+[f'P{i:02d}' for i in range(1,21)]:Image.fromarray(a).save(root/f'{k}.png')
            parents=[['P01'],['P02'],['P03']]
            for arm in ARMS:
                x,q=select(root,parents,arm)
                self.assertEqual(len(x),12);self.assertEqual(sum(q),12);self.assertTrue(all(n>=1 for n in q))
                self.assertEqual(len({tuple(p) for p in x}),12)
                self.assertTrue(all(len(p)==len(set(p)) for p in x))
                self.assertEqual((x,q),select(root,parents,arm))
                if arm in QUOTAS:self.assertEqual(q,QUOTAS[arm])
    def test_dynamic_minimum(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=np.full((10,20),255,dtype=np.uint8);b=np.zeros_like(a)
            for i,k in enumerate(['anchor']+[f'P{j:02d}' for j in range(1,21)]):Image.fromarray(a if i!=1 else b).save(root/f'{k}.png')
            _,q=select(root,[['P01'],['P02'],['P03']],'dynamic')
            self.assertEqual(q[0],1);self.assertEqual(sum(q),12)
