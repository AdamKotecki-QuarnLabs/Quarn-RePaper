import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from context_s08b import extensions,scores,bands,grow
from measure_s08 import visible
from stress_s08b import damage
from guard_s08b import guarded
from export_s08b import export,reconstruct


class ContextTest(unittest.TestCase):
    def setUp(self):
        self.x = np.random.default_rng(42).integers(256,size=(16,25,30),dtype=np.uint8)

    def test_self_and_symmetry(self):
        f = np.arange(len(self.x))^1
        for axis in (0,1):
            for m in scores(self.x,axis,(1,4,12,24)):
                mirrored = m[np.ix_(f,f)]
                np.testing.assert_array_equal(m,mirrored if axis else mirrored.T)
                self.assertTrue(np.all(np.isinf(m[np.arange(len(f)),f])))
                self.assertTrue(np.all(np.isinf(m.diagonal())))
                self.assertTrue(np.all((m>=0)&((m<=1)|np.isinf(m))))

    def test_blank_not_perfect(self):
        a = np.full_like(self.x,255)
        self.assertEqual(next(scores(a,0,[1]))[0,2],1)
        self.assertTrue(all(not v for v in extensions(a).values()))

    def test_exact_ratio(self):
        x = np.full_like(self.x,255)
        x[0,:3,-1] = 0
        x[2,:2,0] = 0
        self.assertAlmostEqual(next(scores(x,0,[1]))[0,2],.2)
        x[3,:5,-1] = 0
        self.assertAlmostEqual(next(scores(x,0,[1]))[0,2],.6)

    def test_bands(self):
        a,b = bands(self.x,1,4)
        np.testing.assert_allclose(a,255-self.x[:,-4:,:].mean(1))
        np.testing.assert_allclose(b,255-self.x[:,:4,:].mean(1))

    def test_no_bridge(self):
        base = [(0,0,2),(0,4,6),(1,0,4),(1,2,6)]
        parts,links = grow(5,base,[(0,2,8)])
        self.assertEqual(links,base)
        self.assertEqual(sorted(len(p) for p in parts),[1,4])

    def test_guard_does_not_discard_frozen(self):
        base = [(0,0,2),(0,4,6),(1,0,4),(1,2,6)]
        c = [np.full((8,8),1.) for _ in range(2)]
        self.assertEqual(guarded(c,base)[1],base)

    def test_damage(self):
        keys = np.arange(418).reshape(2,11,19)*2
        for rep in [1,4,9]:
            order,g = damage(keys,rep,np.random.default_rng(92))
            self.assertEqual(len(set(order)),752)
            self.assertEqual([int((t<0).sum()) for t in g],[21,21])
            if rep==4:
                self.assertEqual([len(set(v)) for v in np.where(g[0]<0)],[3,7])

    def test_roundtrip(self):
        with TemporaryDirectory() as d:
            for tag in ("w1","guard"):
                dest = Path(d)/tag
                a = export(self.x.reshape((8,2,25,30)),dest,tag)
                reread = json.loads((dest/"audit.json").read_text())
                self.assertEqual(len(reread["pixel_sha256"]),16)
                self.assertEqual(a["method"],tag)
                self.assertTrue(set(a["original_links"])<=set(a["links"]))
                self.assertEqual(sum(map(len,a["parts"])),8)
                for p in a["parts"]:
                    self.assertLessEqual(len(visible(p)),2*len(p))

    def test_unknown_method(self):
        with self.assertRaises(ValueError):
            reconstruct(self.x,"invalid")

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            extensions(self.x[:3])
        with self.assertRaises(ValueError):
            extensions(self.x[:,:,:10])
