import unittest,hashlib
import numpy as np
from smooth_s09f import average,WEIGHTS,OUT
from eval_s09f import proposals,verify,read,unpack
from register_s09f import links
from skew_s09f import consensus

class TestPhysical(unittest.TestCase):
    def test_locked(self):
        verify()
        for filename in ('strip_pre','strip_frozen','registration_pre','scale_pre','skew_pre','results'):
            for line in (OUT/(filename+'.sha256')).read_text().splitlines():
                h,p=line.split()
                self.assertEqual(h,hashlib.sha256((OUT.parents[1]/p).read_bytes()).hexdigest())
    def test_replay(self):
        self.assertEqual((OUT/'single.csv').read_bytes(),(OUT.parent/'S09e/auto.csv').read_bytes())
        with np.load(OUT/'single.npz') as s,np.load(OUT.parent/'S09e/sensitivity.npz') as previous:
            np.testing.assert_array_equal(s['lists'],previous['lists'])
    def test_weights(self):
        self.assertEqual(sum(WEIGHTS),1)
        self.assertEqual(average({i/4:i/4+3 for i in range(-3,4)},0),3)
    def test_counts(self):
        for mode in ('single','average','local','local_average'):
            with np.load(OUT/(mode+'.npz')) as s:
                self.assertEqual(len(s['samples']),101)
                np.testing.assert_array_equal(s['pitches'],np.unique(s['samples']))
                for arr in s['lists']:
                    self.assertEqual(len(proposals(arr)),558)
                    for i,b in enumerate(arr):
                        q=b[b[:,:,2]>0]
                        self.assertEqual(sorted(q[:,2]),[1,2,3,4,5])
                        self.assertEqual(len(set(q[:,0])),5)
                        self.assertNotIn(i+1,q[:,0])
    def test_long_unchanged(self):
        base=unpack(OUT/'single.csv')
        for mode in ('average','local','local_average','short_off'):
            np.testing.assert_array_equal(base[:,:2],unpack(OUT/(mode+'.csv'))[:,:2])
    def test_control_is_separate(self):
        self.assertNotEqual(proposals(unpack(OUT/'both_off.csv')),proposals(unpack(OUT/'single.csv')))
    def test_weighted(self):
        for r in read(OUT/'summary.csv'):
            q=[x for x in read(OUT/'subsets.csv') if x['mode']==r['mode']]
            self.assertEqual(sum(int(x['n']) for x in q),100)
            self.assertEqual(float(r['short_mean']),sum(int(x['n'])*int(x['short']) for x in q)/100)
    def test_budget_strips(self):
        rows=read(OUT/'strips.csv')
        for i in range(1,31):
            q=[r for r in rows if int(r['src'])==i and int(r['rank'])]
            self.assertEqual(len(q),5)
            self.assertEqual(len(set(r['dst'] for r in q)),5)
            self.assertNotIn(str(i),{r['dst'] for r in q})
    def test_consensus(self):
        q=[dict(adjusted=x,dy=y,score=.7) for x,y in [(10,0),(11,4),(12,-4),(30,0),(10,100)]]
        self.assertEqual(len(consensus(q)),3)
        self.assertEqual(consensus([]),[])
    def test_reference(self):
        positions=[dict(ok=int(r['ok']),x=float(r['x']) if r['x'] else None,src=r['src']) for r in read(OUT/'skew_positions.csv')]
        trusted={r['src'] for r in positions if r['ok']}
        self.assertEqual(len(trusted),23)
        pairs=read(OUT/'skew_pairs.csv')
        self.assertEqual(len(pairs),36)
        self.assertEqual(set((a['src'],b['src']) for a,b in links(positions)),set((r['left'],r['right']) for r in pairs))
        self.assertEqual(sum(bool(int(r['rank'])) for r in pairs),3)
    def test_reject_ambiguous(self):
        self.assertFalse(list(links([dict(ok=1,x=x) for x in (2,35,38)])))
    def test_two_halves(self):
        pos={r['src']:r for r in read(OUT/'skew_positions.csv')}
        for r in read(OUT/'skew_pairs.csv'):
            for k in ('upper','lower'):
                self.assertLess(float(pos[r['left']][k]),float(pos[r['right']][k]))
