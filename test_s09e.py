import unittest
from context_s09e import OUT,apply,permute
from eval_s09e import read,verify,physical
import numpy as np

def load(mode):
    return read(OUT.parent/'S09d/soft.csv' if mode=='base' else OUT/(mode+'.csv'))
def metrics(mode,axis,limit='rank'):
    return next(r for r in read(OUT/'metrics.csv') if r['mode']==mode and r['group']==axis and r['limit']==limit)

class ContextTests(unittest.TestCase):
    def test_hashes(self):
        verify()
    def test_automatic(self):
        self.assertEqual((OUT/'combined.csv').read_bytes(),(OUT/'auto.csv').read_bytes())
    def test_budgets(self):
        for mode in ('base','guard','fixed','wide','bridge','color','combined'):
            buckets={}
            for r in load(mode):
                self.assertNotEqual(r['src'],r['dst'])
                self.assertIn(r['turn'],('0','1'))
                if int(r['rank']):buckets.setdefault(r['src'],[]).append((int(r['rank']),r['dst']))
            self.assertEqual(len(buckets),189)
            for batch in buckets.values():
                self.assertEqual(sorted(i for i,_ in batch),[1,2,3,4,5])
                self.assertEqual(len({j for _,j in batch}),5)
    def test_lateral_slots(self):
        long=lambda m:[r for r in load(m) if r['side'] in 'RL']
        for m in ['guard','color','combined']:self.assertEqual(long(m),long('base'))
    def test_same_pieces(self):
        for m in ('base','combined','guard','fixed'):
            for r in read(OUT/'pairs.csv'):
                if r['mode']==m and r['rank']!='0':
                    self.assertGreater(int(r['side_rank']),0)
    def test_incomplete_key(self):
        q=read(OUT/'pairs.csv')
        for mode in ('base','fixed','combined'):
            sub=[r for r in q if r['mode']==mode]
            self.assertEqual(len(sub),132)
            self.assertEqual(len(set((r['axis'],r['a'],r['b']) for r in sub)),66)
            positions,targets,_=physical(read(OUT.parent/'S09c2/a_key.csv'))
            self.assertEqual(len(positions),64)
            self.assertEqual(len(set(positions)-{int(r['src']) for r in sub}),3)
            self.assertEqual({(r['axis'],int(r['a']),int(r['b'])) for r in sub},targets)
    def test_conservation(self):
        for r in read(OUT/'metrics.csv'):
            self.assertEqual(int(r['five']),int(r['distinct'])+int(r['both']))
            self.assertEqual(int(r['five']),int(metrics('base',r['group'],r['limit'])['five'])+int(r['won'])-int(r['lost']))
    def test_support(self):
        for m in ('fixed','wide','combined','bridge'):
            for r in read(OUT/(m+'_evidence.csv')):
                self.assertEqual(len({int(r[k])//2 for k in 'abcd'}),3 if m=='bridge' else 4)
                if m in ('combined','fixed'):self.assertTrue(int(r['ac']) or int(r['bd']))
                self.assertLessEqual(float(r['error']),32)
    def test_scramble(self):
        p=permute(np.repeat(np.arange(189),2),np.random.default_rng(42))
        np.testing.assert_array_equal(np.sort(p),np.arange(378))
        np.testing.assert_array_equal(p[1::2],p[::2]^1)
    def test_null_controls(self):
        for m in ('null','guard_null','combined_null'):
            with np.load(OUT/(m+'.npz')) as z:
                self.assertEqual(z['lists'].shape,(100,189,4,5,3))
                self.assertTrue(((z['lists'][...,2]>0).sum(axis=(2,3))==5).all())
    def test_undirected(self):
        rng=np.random.default_rng(31)
        n=40
        x=rng.normal(size=(n,n));y=rng.normal(size=(n,n));y+=y.T
        x[np.arange(n)[:,None]//2==np.arange(n)[None,:]//2]=-np.inf
        y[~np.isfinite(x)]=-np.inf
        out,_=apply(x,np.zeros_like(x),y,np.full(n,400),np.full(n,410))
        np.testing.assert_array_equal(out,out.T)
    def test_period_range(self):
        rows=read(OUT/'periods.csv')
        self.assertEqual(len(rows),103)
        self.assertEqual(sum(int(r['halves']) for r in read(OUT/'sensitivity.csv')),100)
        self.assertEqual({r['pitch'] for r in rows[3:]},{r['pitch'] for r in read(OUT/'sensitivity.csv')})
    def test_previous_counts(self):
        for mode,expected in [('base',(17,1)),('fixed',(15,3)),('combined',(17,11))]:
            self.assertEqual(tuple(int(metrics(mode,k)['five']) for k in 'XY'),expected)
