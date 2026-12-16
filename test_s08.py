import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from assemble_s07 import mirror
from measure_s08 import included,reference,measure,visible,ports
from strips_s08 import chains
from stress_s08 import margin
from duplex_s08 import supported,picture,export
from audit_s08 import match


class TestMixed(unittest.TestCase):
    def test_loss_masks(self):
        a,b = (set(included(209,3,p)) for p in (10,20))
        self.assertEqual((len(a),len(b)),(188,167))
        self.assertTrue(b<a)

    def test_ports_are_invariant_to_page_flip(self):
        for a,b in [((0,2,7),(0,6,3)),((1,2,7),(1,3,6))]:
            self.assertEqual(set(ports(a)),set(ports(b)))

    def test_missing_and_border_distinct(self):
        grids = [np.array([[0,-1,2]])]
        a = measure([[(0,0,0)],[(0,0,2)]],grids)
        self.assertEqual((a["gaps"],a["refused"],a["available"]),(2,2,0))
        b = measure([[(0,0,0),(0,1,2)]],grids)
        self.assertEqual((b["within"],b["refused"]),(1,0))

    def test_absence_below(self):
        grids = [np.array([[1],[-1]]),np.array([[2]])]
        a = measure([[(0,0,0),(1,0,3)]],grids)
        self.assertEqual((a["gaps"],a["refused"],a["cross"],a["mixed_tiles"]),(1,0,1,2))

    def test_complete_up_to_flip(self):
        g = np.array([[0,3],[4,7]])
        p = [(r,c,int(i)) for (r,c),i in np.ndenumerate(g)]
        for q in (p,mirror(p)):
            a = measure([q],[g])
            self.assertEqual((a["correct"],a["complete"],a["clean4"]),(4,1,4))

    def test_inferred_contacts(self):
        p = [(0,0,0),(0,1,2),(1,0,4),(1,1,6)]
        self.assertEqual(len(visible(p)),4)
        with self.assertRaises(ValueError):
            measure([p,p],[np.array([[0,2],[4,6]])])

    def test_bridge(self):
        square = [(0,0,2),(0,4,6),(1,0,4),(1,2,6)]
        self.assertEqual(supported(square+[(0,6,8)]),square)
        self.assertEqual(supported(square[:-1]),[])

    def test_break_loop(self):
        s = np.array([[-np.inf,.9,.1],[.3,-np.inf,.8],[.6,.2,-np.inf]])
        self.assertEqual(chains(s,0.5),[[(0,0,0),(0,1,2),(0,2,4)]])
        self.assertEqual(len(chains(s,.85)),2)

    def test_tied_match(self):
        s = np.array([[-np.inf,.7,.7],[.6,-np.inf,.2],[.6,.1,-np.inf]])
        self.assertEqual(len(chains(s,.5)),3)
        self.assertTrue(np.all(margin(s)<=0))

    def test_no_paint(self):
        images = np.full((6,7,9),255,np.uint8)
        out = picture(images,[(0,0,0),(0,1,2),(1,0,4)])
        self.assertFalse(out[7:,9:].any())
        self.assertTrue((out[:7,:,1]==255).all())

    def test_blank_export(self):
        x = np.zeros((4,2,6,7),np.uint8)
        with TemporaryDirectory() as d:
            output = Path(d)/"result"
            a = export(x,output)
            self.assertEqual(len(a["parts"]),4)
            self.assertFalse(list(output.glob("*.png")))
            with self.assertRaises(FileExistsError):
                export(x,output)

    def test_template(self):
        x = np.random.default_rng(42).random((50,64))
        s,i,j = match(x,x[17:30,14:20])
        self.assertEqual((i,j),(14,17))
        self.assertAlmostEqual(s,1.0)

    def test_strip_link_sources(self):
        from link_s08 import link
        with TemporaryDirectory() as d:
            paths = [Path(d)/f"{k}.npy" for k in range(3)]
            x = np.arange(2800)
            edge = (5*np.sin(x/17)+54).astype(int)
            for path,mask in zip(paths,[np.arange(100)<edge[:,None],
                                        np.arange(100)>=edge[:,None],
                                        np.ones((2800,100),bool)]):
                np.save(path,mask)
            report = link(paths)
            self.assertEqual(report["chains"],[[0,1],[2]])
            self.assertGreater(report["links"][0]["correlation"],.99)
