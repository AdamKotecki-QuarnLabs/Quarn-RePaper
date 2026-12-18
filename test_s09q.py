import unittest, tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from context_s09q import panel

class TestS09q(unittest.TestCase):
    def test_geometry_identical(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'p.png'
            l=np.zeros((20,30),dtype=np.uint8)
            panel(p,l,[l,np.full_like(l,255)],'geometry',2)
            a=np.asarray(Image.open(p))
            self.assertTrue(np.array_equal(a[40:150,100:1200],a[195:305,100:1200]))
    def test_local_does_not_show_far_strokes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'p.png'
            l=np.full((20,30),255,dtype=np.uint8); r=l.copy();r[:,4:]=0
            panel(p,l,[l,r],'local',2)
            a=np.asarray(Image.open(p))
            self.assertTrue(np.array_equal(a[40:150,100:1200],a[195:305,100:1200]))
if __name__=='__main__': unittest.main()
