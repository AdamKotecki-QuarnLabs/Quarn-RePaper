"""Regression tests on the real scan results and frozen weights."""
import hashlib,json,unittest
import numpy as np
from audit_s08l import OUT,ROOT,readrows,report,digest

class Pilot(unittest.TestCase):
    def test_lock(self):
        for line in (OUT/'code.sha256').read_text().splitlines():
            sha,path=line.split()
            self.assertEqual(digest(ROOT.parent/path),sha)
        self.assertEqual(digest(OUT/'lock.json'),'0a4face1ae2c27348a4ebb680686f4e0a8ec5eb13ecdd98a1218e95e6781f0b6')
        lock=json.loads((OUT/'lock.json').read_text())
        self.assertEqual(lock['weights'],digest(OUT/'weights.npz'))
        for key in ['inputs','outputs']:
            self.assertEqual(len(lock[key]),20)
            self.assertTrue(all(f.startswith('D2_') and '.ref.' not in f for f in lock[key]))

    def test_weights(self):
        with np.load(OUT/'weights.npz',allow_pickle=False) as w:
            for m in ['direct','diffusion']:
                self.assertEqual(sum(w[k].size for k in w.files if k.startswith(m)),81608)
                self.assertEqual(w[m+'_0.weight'].shape,(160,298))
                self.assertEqual(w[m+'_6.weight'].shape,(8,96))
            self.assertTrue(all(np.isfinite(w[k]).all() for k in w.files))

    def test_support(self):
        a=readrows(OUT/'masks.csv')
        self.assertEqual(len({(r['group'],r['doc']) for r in a}),120)
        self.assertTrue(all(int(r[k])==0 for r in a for k in ['on_paper','area_delta','overlap_delta']))
        b=readrows(OUT/'coverage.csv')
        self.assertEqual([sum(int(r[k]) for r in b) for k in ['windows','aligned','candidate','evaluated','unmasked_edits']],
                         [9542,5755,352263,215178,0])
        self.assertEqual(sum(int(r['targets']) for r in a if r['group']=='D2'),352263)

    def test_counts(self):
        pages=readrows(OUT/'pages.csv')
        rows=readrows(OUT/'summary.csv')
        keys=['tp','fp','fn','tn']
        for row in rows:
            summary=report(np.array([int(row[k]) for k in keys]))
            self.assertEqual({k:str(v) for k,v in summary.items()},{k:row[k] for k in summary})
            if row['subset']=='all':
                for collection in [pages,[r for r in rows if '-' in r['subset']]]:
                    for k in keys:
                        self.assertEqual(sum(int(r[k]) for r in collection if r['method']==row['method']),int(row[k]))
        self.assertEqual([r['f1'] for r in rows[:4]],['0.0','0.377225','0.683598','0.607917'])

    def test_page_comparison(self):
        pages=readrows(OUT/'pages.csv')
        vals={(r['doc'],r['method']):float(r['f1']) for r in pages}
        docs=set(d for d,m in vals)
        self.assertEqual(len(docs),20)
        self.assertTrue(all(vals[d,'direct']>vals[d,'diffusion']>vals[d,'linear'] for d in docs))
        self.assertEqual([r['wins'] for r in readrows(OUT/'bootstrap.csv')],['20','0'])
