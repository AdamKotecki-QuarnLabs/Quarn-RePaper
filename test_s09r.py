import unittest,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from context_s09r import panel,seam_cost,local_distance
from eval_s09r import score
class TestS09r(unittest.TestCase):
    def test_binary_stroke_cost(self):
        l=np.zeros((20,30),dtype=np.uint8)
        self.assertEqual(seam_cost(l,l),0)
        self.assertEqual(seam_cost(l,np.full_like(l,255)),1)
    def test_local_panel_retains_stroke(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'p.png';l=np.full((20,30),255,dtype=np.uint8);r=l.copy();r[5:10,:2]=0
            panel(p,l,[l,r,l,l,l],'local',4)
            x=np.asarray(Image.open(p));self.assertFalse(np.array_equal(x[15:115,550:700],x[148:248,550:700]))
    def test_rejection(self):
        k=[dict(id=1,answer='A'),dict(id=2,answer='N')]
        d={1:dict(choice='N',ranked=['A']),2:dict(choice='N',ranked=[])}
        m=score(k,d);self.assertEqual((m['top1'],m['top3'],m['absent_reject']), (0,1,1))
