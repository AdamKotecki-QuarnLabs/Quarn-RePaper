import json
from pathlib import Path
import unittest

import numpy as np
from run_s02b import contrasts, direction, measure, pairs, similarity, split, summarize
from stress_s02b import hard_negatives
from all_pairs_s02b import aggregate


class TestS02b(unittest.TestCase):
    def test_pairing(self):
        names = [str(n) for n in range(100)]
        self.assertEqual(pairs(names), pairs(names[::-1]))
        self.assertCountEqual([v for p in pairs(names) for v in p], names)
        for bad in (names[1:], names + names):
            with self.assertRaises(ValueError):
                pairs(bad)

    def test_holdout(self):
        p = [np.tile(np.arange(701), (2, 1))]
        (a, _), (b, _) = split(p, p)
        self.assertGreaterEqual(b.min() - a.max() - 1, 40)
        self.assertEqual(a.shape, b.shape)

    def test_ties_and_parity(self):
        far, near, _ = contrasts(6)
        self.assertEqual(far.sum(), 4)
        self.assertFalse(np.any(far & near))
        self.assertTrue(np.array_equal(far, far.T))
        r = measure(np.zeros((12, 12)))
        self.assertEqual(r["far"], .5)
        self.assertEqual(r["near"], .5)
        self.assertEqual(r["top1"], r["chance"])

    def test_offset_and_transfer(self):
        rng = np.random.default_rng(77)
        a, b = rng.normal(size=(2, 24, 2, 720))
        # Deliberately plant a shifted copy in a different page.
        b[3:, 0] = a[:-3, 1]
        ok = direction(list(a), list(b), rng)
        self.assertEqual(ok["shift"], 2)
        self.assertEqual(ok["far"], 1.)
        self.assertEqual(ok["top1"], 1.)
        # Change only the test half. The chosen shift must not change.
        b[:, 0, 380:] = rng.normal(size=(24, 340))
        broken = direction(list(a), list(b), rng)
        self.assertEqual(broken["shift"], 2)
        self.assertLess(broken["far"], .85)

    def test_zero_page_signal(self):
        self.assertTrue(np.all(similarity(np.ones((6, 250)), np.ones((5, 250))) == 0))

    def test_retrieval_no_self_or_end(self):
        rng = np.random.default_rng(321)
        paths = {}
        for page in range(2):
            cuts = rng.normal(size=(6, 600))
            paths[page] = [cuts[i:i+2] for i in range(5)]
        r = hard_negatives(paths)
        self.assertEqual(r["queries"], 8)
        self.assertEqual(r["best_overall"], 8)
        self.assertEqual(r["best_other_page"], 0)

    def test_pair_aggregation(self):
        x = np.arange(25).reshape(5, 5) / 50.
        x = x + x.T
        np.fill_diagonal(x, 0)
        out = aggregate(x)
        estimates = []
        for i in range(len(x)):
            m = np.delete(np.delete(x, i, 0), i, 1)
            estimates.append(m[np.triu_indices(4, 1)].mean())
        self.assertAlmostEqual(out["min_delete_one"], min(estimates))
        self.assertAlmostEqual(out["max_delete_one"], max(estimates))
        self.assertAlmostEqual(out["mean"], np.mean(estimates))

    def test_exploratory_totals(self):
        root = Path(__file__).parent / "docs/S02b"
        for item in json.loads((root / "all_pairs.json").read_text()):
            n = item["pages"]
            self.assertEqual(item["pairs"], n*(n-1)//2)
            self.assertLessEqual(item["min_delete_one"], item["mean"])
            self.assertGreaterEqual(item["max_delete_one"], item["mean"])
            self.assertAlmostEqual(item["high"] - item["low"], 3.92*item["jackknife_se"])

    def test_recount(self):
        root = Path(__file__).parent / "docs/S02b"
        for group in ("D2", "D3"):
            results = json.loads((root / (group + ".json")).read_text())
            rows = results["rows"]
            self.assertEqual(summarize(rows), results["summary"])
            self.assertEqual([x["pages"] for x in rows], pairs([p for r in rows for p in r["pages"]]))
            stress = json.loads((root / ("stress_" + group + ".json")).read_text())
            r = stress["retrieval"]
            self.assertEqual(r["queries"], r["strips"] - 2*len(rows))
            self.assertLessEqual(r["best_overall"], min(r["best_in_page"], r["true_beats_cross"]))
            self.assertEqual(len(stress["sensitivity"]["values"]), 12)
