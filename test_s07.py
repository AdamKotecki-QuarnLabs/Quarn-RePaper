import json
from pathlib import Path
import unittest
import numpy as np
from run_s07 import check_key, paired_cost, questions, shuffle, N, SHAPE
from assemble_s07 import components, frame, layouts, mutual, mirror, render, border_widths
from control_s07 import canonical, accuracy
from transfer_s07 import split_pair


class DuplexTests(unittest.TestCase):
    def setUp(self):
        self.a = np.arange(2*N).reshape(N,2)[:,0].reshape(SHAPE)
        self.b = self.a[:,::-1]^1

    def test_side_symmetry(self):
        check_key((self.a,self.b))
        self.assertEqual(canonical(self.a),canonical(self.b))
        self.assertEqual(accuracy(self.b,self.a),dict(position=209,right=198,down=190))
        with self.assertRaises(ValueError):
            check_key((self.a,self.a^1))

    def test_pairing(self):
        x,inv = shuffle(np.arange(418))
        self.assertTrue(np.array_equal(x[inv],np.arange(418)))
        self.assertTrue(np.array_equal(inv[::2]^1,inv[1::2]))
        self.assertEqual(len(questions(self.a,"right")[0]),198)
        self.assertEqual(len(questions(self.a,"down")[0]),190)

    def test_cost_reflection(self):
        images = np.random.default_rng(42).integers(256,size=(8,5,4))
        for axis in ("right","down"):
            a,b = paired_cost(images,axis)
            self.assertTrue(np.isinf(a[0,:2]).all())
            self.assertTrue(np.isinf(b[0,:2]).all())
            self.assertEqual(b[0,2],a[3,1] if axis=="right" else a[1,3])

    def test_tied_blank(self):
        a,b = paired_cost(np.ones((8,5,3)),"right")
        self.assertEqual(len(mutual(a+b)),0)
        self.assertEqual(len(components([a+b,a+b])),4)

    def test_mirror_pack(self):
        part = ((0,0,0),(0,1,3))
        self.assertEqual(mirror(mirror(part)),part)
        all_ways = list(layouts([part,((0,0,4),)],(1,3)))
        self.assertEqual(len(all_ways),4)
        for g in all_ways:
            self.assertEqual(sorted(g.ravel()//2),[0,1,2])
        with self.assertRaises(ValueError):
            list(layouts([part],(1,2),limit=1))

    def test_frame(self):
        x = np.full((2,12,10),255,dtype=np.uint8)
        x[:,2:8,1:7] = 0
        self.assertEqual(frame(np.array([[0]]),border_widths(x)),10)

    def test_virtual_pair(self):
        a,b = np.random.default_rng(3).integers(256,size=(2,55,76))
        x = split_pair(a,b)
        np.testing.assert_array_equal(render(x,self.a),a)
        np.testing.assert_array_equal(render(x,self.b),b)

    def test_accounting(self):
        root = Path(__file__).parent/"docs/S07"
        data = json.loads((root/"results.json").read_text())
        for test in ("known","blind"):
            r = data[test]
            self.assertEqual(sum(v["n"] for v in r["blank"].values()),388)
            for k in ("front","back","both"):
                self.assertEqual(r["total"][k]["hits"],r["right"][k]["hits"]+r["down"][k]["hits"])
                self.assertLessEqual(r["total"][k]["hits"],r["total"][k]["top5"])
            t = r["total"]
            self.assertEqual(t["both"]["hits"],t[t["best_single"]]["hits"]+t["fixed"]-t["lost"])
        info = json.loads((root/"assembly.json").read_text())
        self.assertEqual(sum(info["components"]),209)
        self.assertEqual(info["correct"],info["attempts"])
        other = json.loads((root/"transfer.json").read_text())
        self.assertEqual(len(other["pages"]),10)
        for test in ("known","blind"):
            self.assertEqual(other["total"][test]["both"],sum(p[test]["both"] for p in other["pages"]))
