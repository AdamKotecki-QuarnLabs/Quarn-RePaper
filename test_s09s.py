import unittest,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from beam_s09s import expansions,cost,load_path,panel
class TestS09s(unittest.TestCase):
    def test_expansion(self):
        beam=[['S11'],['S12'],['S13']]
        x=expansions(beam,2)
        self.assertEqual(len(x),15)
        self.assertEqual(len({tuple(p) for p in x}),15)
        self.assertTrue(all(p[:1] in beam for p in x))
        self.assertEqual(len(expansions([[]],1)),5)
    def test_no_recovery_after_loss(self):
        self.assertNotIn(['S11','S21'],expansions([['S12'],['S13'],['S14']],2))
    def test_chain_cost_and_pixels(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);a=np.zeros((10,20),dtype=np.uint8);b=np.full_like(a,255)
            for k,v in [('anchor',a),('S11',a),('S21',b)]:Image.fromarray(v).save(root/f'{k}.png')
            self.assertEqual(cost(root,['S11','S21']),1)
            self.assertEqual(np.concatenate(load_path(root,['S11','S21']),axis=1).shape,(10,60))
            panel(root/'panel.png',root,[['S11','S21']])
            self.assertTrue((root/'panel.png').exists())
