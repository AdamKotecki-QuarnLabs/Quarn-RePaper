import csv
import json
import unittest

import numpy as np
from features_s04 import ROOT, features, split_pages, windows, candidate_block
from model_s04 import folds, predict
from run_s04 import METHODS, ranks, verify
from control_s04 import scramble


class TestS04(unittest.TestCase):
    def test_splits(self):
        parts = split_pages()
        all_test = []
        for label, train, group, test in folds():
            if label == "external":
                self.assertEqual(len(train), 100)
                self.assertEqual(group, "D2")
                self.assertEqual(parts["D2"], test)
            else:
                self.assertTrue(set(train).isdisjoint(test))
                self.assertEqual((len(train), len(test)), (80, 20))
                all_test.extend(test)
        self.assertEqual(len(set(all_test)), 100)

    def test_permutation(self):
        rng = np.random.default_rng(42)
        a = rng.normal(size=(6, 41, 10))
        b = rng.normal(size=(13, 41, 10))
        order = rng.permutation(len(b))
        ref = features(a, b)
        self.assertEqual(ref.shape, (6, 13, 43))
        np.testing.assert_allclose(features(a, b[order]), ref[:, order], atol=1e-10)

    def test_flat(self):
        a = np.zeros((3, 41, 10))
        self.assertTrue(np.isfinite(features(a, a)).all())

    def test_candidate_count(self):
        rng = np.random.default_rng(45)
        x = rng.normal(size=(9, 2, 789, 10))
        a, q, t = windows(x, False)
        data, y = candidate_block(a, q, t, "D3", "D027")
        self.assertEqual(data.shape, (2, 8, 35, 43))
        self.assertTrue((y.sum(-1)==1).all())
        fake = scramble(a, rng)
        np.testing.assert_array_equal(fake[:, 0], a[:, 0])
        self.assertTrue((fake[:-1, 1, 2, 0, 0] != a[:-1, 1, 2, 0, 0]).all())
        _, truth = candidate_block(fake, q, t, "D3", "D027")
        np.testing.assert_array_equal(truth, y)

    def test_tree_threshold(self):
        m = dict(intercept=-1, nfeatures=1, trees=[[[0, .5, 1, 2], [2], [-2]]])
        np.testing.assert_array_equal(predict(m, np.array([[.5],[.501]])), [1,-3])
        with self.assertRaises(ValueError):
            predict(m, np.array([[np.nan]]))

    def test_stable_ranking(self):
        y = np.array([[False, True, False]])
        self.assertEqual(ranks(np.ones(y.shape), y).item(), 2)
        with self.assertRaises(ValueError):
            ranks(np.ones(y.shape), ~y)

    def test_reports(self):
        root = ROOT / "S04"
        summary = json.loads((root / "results.json").read_text())
        with (root / "pages.csv").open() as f:
            rows = list(csv.DictReader(f))
        for group, result in summary.items():
            items = [r for r in rows if r["group"]==group]
            self.assertEqual(len(set(r["page"] for r in items)), result["pages"])
            self.assertEqual(sum(int(r["contacts"]) for r in items), result["contacts"])
            for name in METHODS:
                self.assertEqual(sum(int(r[name]) for r in items), result["methods"][name]["hits"])
            for label, _, g, pages in folds():
                if g == ("D3" if group=="raw" else group):
                    self.assertEqual(sorted(r["page"] for r in items if r["fold"]==label), sorted(pages))
            self.assertEqual(sum(int(r["full_both"]) for r in items), result["methods"]["full"]["both"])
            verify(group, result)
        self.assertEqual(len(json.loads((root/"weights.json").read_text())), 12)
