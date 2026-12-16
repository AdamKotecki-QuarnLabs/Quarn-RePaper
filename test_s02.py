import json
from pathlib import Path
import unittest

import numpy as np
from run_s02 import profiles, chain, scores, summarize


class TestS02(unittest.TestCase):
    def test_conflicting_edges_no_cycle(self):
        s = np.array([[10, 9, 0], [8, 10, 7], [6, 0, 10]])
        self.assertEqual(chain(s), [0, 1, 2])

    def test_shape_ignores_texture(self):
        rng = np.random.default_rng(42)
        masks = [(np.abs(np.arange(80) - rng.integers(30, 50, (950, 1))) < 20).astype(np.uint8)
                 for _ in range(4)]
        blank = [profiles(m, m * 0) for m in masks]
        ink = [profiles(m, rng.integers(0, 256, m.shape, dtype=np.uint8)) for m in masks]
        np.testing.assert_array_equal(scores(ink)["shape"], scores(blank)["shape"])

    def test_shuffled_seams(self):
        rng = np.random.default_rng(4)
        edges = rng.normal(size=(6, 2, 600))
        idx = [2, 3, 0, 4, 1]
        mats = scores([edges[k:k+2] for k in idx])
        for s in mats.values():
            self.assertEqual([idx[i] for i in chain(s)], list(range(5)))

    def test_reports(self):
        folder = Path(__file__).parent / "docs/S02"
        control = json.loads((folder / "controls.json").read_text())
        for g in ("D2", "D3"):
            r = json.loads((folder / (g + ".json")).read_text())
            self.assertEqual(summarize(list(r["pages"].values())), r["summary"])
            self.assertEqual(control[g]["correct"]["reshuffled"], r["summary"]["shape"]["correct"])
        raw = json.loads((folder / "raw.json").read_text())
        for key, n in raw["totals"].items():
            self.assertEqual(sum(r[key] for r in raw["pages"].values()), n)
        for r in raw["pages"].values():
            self.assertLessEqual(r["correct"], r["possible"])
            self.assertLess(r["possible"], r["matched"])
