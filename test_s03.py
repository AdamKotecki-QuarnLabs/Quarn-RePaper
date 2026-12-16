import json
from pathlib import Path
import unittest

import numpy as np
from run_s03 import CAL, MM, MODES, SPAN, STEP, compare, crop, evaluate, layout, offsets
from ink_s03 import joint
from darpa_s03 import span


class TestS03(unittest.TestCase):
    def test_alignment_sign(self):
        rng = np.random.default_rng(451)
        a = rng.normal(size=(4, 2, 780))
        disp = [0, -6, 9, 2]
        for j in range(1, len(a)):
            a[j, 0] = np.roll(a[j-1, 1], disp[j]-disp[j-1])
        np.testing.assert_array_equal(offsets(a[:, :, :CAL]), disp)
        data = crop(a, True)
        np.testing.assert_array_equal(data[1:, 0], data[:-1, 1])

    def test_holdout(self):
        x = np.broadcast_to(np.arange(790), (9, 2, 790)).copy()
        x[:, :, :CAL] = np.random.default_rng(522).integers(-1000, -1, (9, 2, CAL))
        self.assertGreaterEqual(crop(x, True).min(), CAL)
        with self.assertRaises(ValueError):
            crop(x[..., :SPAN], False)

    def test_known_contacts_and_parity(self):
        rng = np.random.default_rng(42)
        boundaries = rng.normal(size=(10, SPAN))
        x = np.stack([boundaries[:-1], boundaries[1:]], axis=1)
        for mm in MM:
            length = 2*round(mm/STEP/2)
            for mode in MODES:
                tiles, q, t = layout(x, length, mode)
                self.assertEqual(len(t), 1 if mode == "grid" else 2)
                for pool in evaluate(tiles, q, t, rng).values():
                    self.assertTrue(np.all(pool == 1), (mm, mode))

    def test_row_key_geometry(self):
        x = np.broadcast_to(np.arange(SPAN), (11, 2, SPAN))
        for mode in MODES:
            tiles, q, t = layout(x, 82, mode)
            rows = tiles.shape[2]
            s = tiles[:, 0].reshape(-1, 82)
            for i, index in enumerate(q):
                true = set(np.flatnonzero([len(np.intersect1d(s[index], piece)) > 0
                                           for piece in s[(i+1)*rows:(i+2)*rows]]) + (i+1)*rows)
                self.assertEqual(set(t[:, i]), true)

    def test_flat_and_trend(self):
        a = np.arange(32.)[None, :]
        np.testing.assert_array_equal(compare(a, a), [[0.]])
        rng = np.random.default_rng(10)
        m = rng.normal(size=(4, 32))
        np.testing.assert_allclose(compare(m, m), compare(m+a, m-3*a), atol=1e-10)
        z = np.stack((m, m), axis=2)
        np.testing.assert_allclose(joint(z, z), compare(m, m))

    def test_darpa_projection(self):
        m = np.ones((122, 18), dtype=bool)
        self.assertAlmostEqual(span(m), 122.)
        self.assertAlmostEqual(span(m.T), 122.)

    def test_s03_reports(self):
        root = Path(__file__).parent / "docs/S03"
        for group, n in [("D2", 487), ("D3", 2192)]:
            data = json.loads((root / (group+".json")).read_text())["results"]
            extra = json.loads((root / ("ink_"+group+".json")).read_text())["results"]
            for mm in MM:
                for mode in MODES:
                    key = f"{mode}-{mm}-"
                    full, fixed = data[key+"full"], data[key+"fixed"]
                    self.assertEqual(full["contacts"], n*(1 if mode=="grid" else 2))
                    self.assertLessEqual(full["hits"], fixed["hits"])
                    self.assertLessEqual(full["top1_pct"], full["top5_pct"])
                    self.assertLessEqual(full["k95_pool"], full["pool_max"])
                    mixed = extra[key+"joint"]
                    self.assertAlmostEqual(mixed["top1_pct"]-full["top1_pct"], mixed["delta_shape_pp"])
                    if mm == 40:
                        self.assertEqual(full, fixed)
