import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from assemble_s07 import mirror
from review_s08e import strength, contrast, bottleneck, describe, ranked, METHODS
from report_s08e import budget, probabilities
from run_s08e import fingerprint
from remix_s08e import reassign, original
from export_s08e import export, marker, page
from measure_s08 import visible


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.p = ((0,0,0),(0,1,2),(1,0,4),(1,1,6))
        self.x = np.random.default_rng(42).integers(256,size=(8,8,7),dtype=np.uint8)

    def test_white_and_single_pixel(self):
        self.assertEqual(strength([(0,0,0),(1,1,1)],"combined"),.4)
        self.assertEqual(strength([(1,-1,0),(1,-1,0)],"combined"),0)
        self.assertEqual(strength([(1,-1,0),(1,-1,0)],"vote"),2)

    def test_soft(self):
        a,b = np.array([4.,4.,100.]),np.array([60.,60.,156.])
        self.assertAlmostEqual(contrast(a,b),(96/255)**2)
        self.assertEqual(contrast(a,b[::-1]),0)

    def test_mirror(self):
        self.assertEqual(describe(self.x,[self.p]),describe(self.x,[mirror(self.p)]))

    def test_side_order(self):
        pair = [(.95,1,4),(.02,-1,1)]
        for method in METHODS[:-1]:
            self.assertEqual(strength(pair,method),strength(pair[::-1],method))

    def test_skip_redundant_weak_edge(self):
        edges = sorted(visible(self.p))
        values = {e:[(i/4,1,2)] for i,e in enumerate(edges)}
        self.assertEqual(bottleneck(self.p,edges,values,"similarity"),(.25,edges[1]))

    def test_disconnected(self):
        with self.assertRaises(ValueError):
            bottleneck(self.p,[],{},"similarity")

    def test_budget(self):
        self.assertEqual([budget(n,"10") for n in (0,1,9,10,11,15,20,21)],[0,1,1,1,2,2,2,3])
        self.assertEqual(budget(10,"20"),2)
        self.assertEqual(budget(0,"first"),0)

    def test_tied_cutoff(self):
        rows = [dict(ink=s) for s in (1,0,1,2)]
        self.assertEqual(probabilities(rows,"ink",2),[.5,1,.5,0])
        self.assertEqual(probabilities(rows,"random",1),[.25]*4)

    def test_tie_order(self):
        rows = [dict(combined=0,tie=s) for s in ("b","a")]
        self.assertEqual(ranked(rows),rows[::-1])

    def test_preserve_layout(self):
        before = self.x.copy()
        row = describe(self.x,[self.p,((0,0,8),)])[0]
        self.assertIn(row["witness"],visible(self.p))
        np.testing.assert_array_equal(self.x,before)

    def test_layout_marker(self):
        self.assertEqual(marker(self.p,(0,0,2)),(2,2,1,0,1,1))
        self.assertEqual(marker(self.p,(1,0,4)),(2,2,0,1,1,1))
        self.assertEqual(marker(mirror(self.p),(1,0,4)),(2,2,1,1,2,1))
        self.assertEqual(page([self.p],describe(self.x,[self.p])).count("<svg"),2)

    def test_export_blank(self):
        with TemporaryDirectory() as d:
            folder = Path(d)/"result"
            self.assertEqual(export(np.full((4,2,8,9),255,np.uint8),folder),[])
            self.assertIn("Brak grup",(folder/"review.html").read_text())
            self.assertTrue((folder/"audit.json").is_file())
            with self.assertRaises(FileExistsError):
                export(np.full((4,2,8,9),255,np.uint8),folder)

    def test_remix(self):
        grids = np.arange(0,80,2).reshape(10,2,2)
        x = np.arange(80)
        y,gs,plan = reassign(x,grids,1,66)
        np.testing.assert_array_equal(np.sort(y),x)
        self.assertTrue(np.all((plan[::2]-1)//2 != (plan[1::2]-1)//2))
        for g,a,b in zip(gs,plan[::2],plan[1::2]):
            self.assertTrue(np.all(y[g]//8==(a-1)//2))
            self.assertTrue(np.all(y[g^1]//8==(b-1)//2))

    def test_source_numbers(self):
        self.assertEqual(original("1:0.1.1.0-1.0.2.1",[1,2,3,4],19),"1:1.1.1-4.0.16")

    def test_signature(self):
        grids = [np.array([[2]]),np.array([[5]])]
        owner = {1:0,2:1}
        self.assertEqual(fingerprint(grids,[(0,2,4)],owner),fingerprint(grids,[(0,5,3)],owner))
