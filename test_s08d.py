import unittest
from unittest.mock import patch
import numpy as np
from assemble_s07 import mirror
from faces_s08d import blocks, votes, reverse, refine, reconstruct
from group_s08c import contacts
from measure_s08 import visible


class FaceTests(unittest.TestCase):
    def setUp(self):
        self.x = np.full((6,6,6),255,np.uint8)
        self.e = (0,0,2)

    def test_reverse(self):
        self.assertEqual(reverse(self.e),(0,3,1))
        self.assertEqual(reverse((1,0,2)),(1,1,3))
        self.assertEqual(reverse(reverse(self.e)),self.e)

    def test_blank(self):
        self.assertEqual(votes(self.x,[self.e])[self.e],(0,0.))

    def test_ink_only_one_endpoint(self):
        self.x[0,2,-1] = 0
        self.assertEqual(votes(self.x,[self.e])[self.e],(-1,0.))

    def test_unique_and_tied(self):
        self.x[0,2,-1] = self.x[2,2,0] = self.x[1,2,0] = 0
        self.assertEqual(votes(self.x,[self.e])[self.e],(1,1.))
        self.x[4,2,0] = 0
        self.assertEqual(votes(self.x,[self.e])[self.e],(-1,1.))

    def test_tied_incoming(self):
        self.x[0,2,-1] = self.x[2,2,0] = self.x[4,2,-1] = 0
        self.assertEqual(votes(self.x,[self.e])[self.e],(-1,1.))

    def test_vertical(self):
        self.x[0,-1,2] = self.x[2,0,2] = 0
        self.assertEqual(votes(self.x,[(1,0,2)])[(1,0,2)],(1,1.))

    def test_separate_paths(self):
        edges = [(0,1,1,-1),(1,2,1,1),(0,2,-1,1)]
        self.assertEqual(list(blocks({0,1,2},edges,"paths")),[{0,1,2}])
        self.assertEqual(list(blocks({0,1,2},edges,"both")),[{0},{1,2}])

    def test_recheck_induced_graph(self):
        edges = [(0,1,1,-1),(1,2,1,-1),(0,2,-1,1)]
        self.assertEqual(len(list(blocks({0,1,2},edges,"paths"))),3)

    def test_no_blank_bridge_without_vote(self):
        for pair in [(0,0),(-1,1),(-1,0)]:
            self.assertEqual(len(list(blocks({0,1},[(0,1,*pair)],"blank"))),2)
        self.assertEqual(len(list(blocks({0,1},[(0,1,1,0)],"blank"))),1)

    def test_anchor_and_flip(self):
        p = ((0,0,0),(0,1,2),(1,0,4),(1,1,6))
        old = [p,((0,0,8),),((0,0,10),)]
        full = p+((0,2,8),(1,2,10))
        for part in [full,mirror(full)]:
            edges = visible(part)-contacts(old)
            evidence = {k:(1 if e[0] else -1,0.5) for e in edges for k in (e,reverse(e))}
            with patch("faces_s08d.votes",return_value=evidence):
                outs,_ = refine(None,old,[part])
            for out in outs.values():
                self.assertEqual(out,old)

    def test_uniform_images(self):
        out,base,audit = reconstruct(self.x)
        self.assertEqual(out,base)
        self.assertFalse(audit["votes"])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            reconstruct(self.x[:-1])

    def test_one_side_only(self):
        edges = [(0,1,-1,1),(1,2,-1,-1)]
        self.assertEqual(list(blocks({0,1,2},edges,"either")),[{0,1},{2}])
        self.assertEqual(list(blocks({0,1,2},edges,"both")),[{0},{1},{2}])

    def test_paths_in_layout_frame(self):
        p = ((0,0,0),(0,1,2),(1,0,4),(1,1,6))
        old = [p,((0,0,8),)]
        full = p+((0,2,8),)
        e = next(iter(visible(full)-contacts(old)))
        with patch("faces_s08d.votes",return_value={e:(1,.9),reverse(e):(-1,.5)}):
            for part in (full,mirror(full)):
                outs,_ = refine(None,old,[part],("paths","either"))
                self.assertEqual(outs["paths"],old)
                self.assertEqual(contacts(outs["either"]),visible(full))

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            list(blocks({0},[],"missing"))
