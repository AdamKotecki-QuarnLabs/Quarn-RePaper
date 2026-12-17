import unittest
import numpy as np
from eval_s09g import verify,OUT,read,geometry,key,vertex
from eval_extra_s09g import locked
from rank_s09g import list5,SHIFT,field

class TestStripDecomposition(unittest.TestCase):
    def test_hashes(self):
        verify()
        for name in ('ctrl_pre','ctrl','darpa_pre','darpa_frozen','interior_pre','int_frozen','length_pre','len_frozen','results'):
            locked(name)
    def test_exact_replay(self):
        self.assertEqual((OUT/'darpa_replay.csv').read_bytes(),(OUT.parent/'S09e/auto.csv').read_bytes())
        self.assertEqual((OUT/'baseline.csv').read_bytes(),(OUT.parent/'S09f/strips.csv').read_bytes())
    def test_key(self):
        pos,q=key();self.assertEqual(len(pos),23)
        self.assertEqual(len({(v['left'],v['right']) for v in q}),18)
        self.assertEqual(len({v['src'] for v in q}),22)
        self.assertEqual(len({vertex(r) for r in q}),36)
        for t in q:
            i,j=vertex(t)
            self.assertIn((j^1,i^1),{vertex(r) for r in q})
    def test_geometry(self):
        pos,q=key()
        imgs=[range(1700+i//2) for i in range(60)]
        ok,d=geometry(pos,imgs)
        self.assertTrue(np.allclose(d,-d.T))
        for t in q:
            i,j=vertex(t)
            self.assertTrue(ok[i,j]);self.assertFalse(ok[i,j^1])
            self.assertEqual(d[j^1,i^1],d[i,j]+len(imgs[j])-len(imgs[i]))
    def test_budget(self):
        for name in ('baseline','lines','border','cnn','old_cnn','shuffle','plus','minus','interior','inset',
                     'darpa_net','darpa_mixed','darpa_replay'):
            batches={}
            for r in read(OUT/(name+'.csv')):
                self.assertNotEqual(r['src'],r['dst'])
                self.assertIn(int(r['turn']),(0,1))
                if int(r['rank']):batches.setdefault(r['src'],[]).append(r)
            self.assertEqual(len(batches),189 if name.startswith('darpa') else 30)
            for batch in batches.values():
                self.assertEqual(sorted(int(r['rank']) for r in batch),[1,2,3,4,5])
                self.assertEqual(len({r['dst'] for r in batch}),5)
    def test_same_vertical_input(self):
        with np.load(OUT/'blind.npz') as z:
            for k in ('border','cnn'):np.testing.assert_array_equal(z[k+'_lag'],z['lines_lag'])
            for k in ('lines','baseline','border','cnn'):
                self.assertTrue(np.isfinite(z[k+'_score']).all())
                self.assertEqual(z[k+'_lag'].shape,(60,60))
                self.assertLessEqual(np.abs(z[k+'_lag']).max(),180)
    def test_consistent_summaries(self):
        for name in ('metrics','controls'):
            for r in read(OUT/(name+'.csv')):
                self.assertEqual(int(r['pairs'])+int(r['both']),int(r['five']))
                self.assertEqual(int(r['five'])+int(r['missed_aligned'])+int(r['missed_unaligned']),36)
                self.assertEqual(int(r['five_aligned'])+int(r['missed_aligned']),int(r['aligned3']))
    def test_label_permutation(self):
        rng=np.random.default_rng(413)
        order=(2*rng.permutation(30)[:,None]+(np.arange(2)^rng.integers(2,size=(30,1)))).ravel()
        with np.load(OUT/'blind.npz') as z:
            m=z['cnn_score'];t=z['lines_lag']
        def restore(pred,perm):
            return {(int(perm[vertex(v)[0]]),int(perm[vertex(v)[1]]),v['rank'],v['side_rank']) for v in pred}
        ix=np.ix_(order,order)
        self.assertEqual(restore(list5(m,t),np.arange(60)),restore(list5(m[ix],t[ix]),order))
    def test_prior_hits(self):
        rows=[r for r in read(OUT/'pairs.csv') if r['scope']=='blind30' and r['mode']=='baseline' and int(r['rank'])]
        self.assertEqual(len(rows),3)
        self.assertEqual(sorted(abs(float(r['error'])) for r in rows),[30.,30.,62.])
    def test_short_edges_constant(self):
        def short(m):return [r for r in read(OUT/('darpa_'+m+'.csv')) if r['side'] in ('B','T')]
        self.assertEqual(short('net'),short('replay'));self.assertEqual(short('mixed'),short('replay'))
    def test_cross_reservations(self):
        def slots(m):return {(r['src'],r['rank']) for r in read(OUT/('darpa_'+m+'.csv')) if r['side'] in ('L','R') and int(r['rank'])}
        self.assertEqual(slots('net'),slots('replay'));self.assertEqual(slots('mixed'),slots('replay'))
    def test_cross_counts(self):
        for s in ('net','mixed','replay'):
            a,b,c=[r for r in read(OUT/'cross.csv') if r['mode']==s]
            for k in ('n','five','first','pairs','side_five'):self.assertEqual(int(a[k])+int(b[k]),int(c[k]))
    def test_length(self):
        for r in read(OUT/'length_summary.csv'):
            values=[int(t['hits']) for t in read(OUT/'starts.csv') if t['length']==r['length']]
            self.assertEqual(len(values),42-int(r['length']))
            self.assertEqual(round(float(np.mean(values)),3),float(r['mean']))
    def test_main(self):
        res={r['mode']:r for r in read(OUT/'metrics.csv') if r['scope']=='blind30'}
        self.assertEqual([int(res[m]['aligned3']) for m in ['baseline','lines']],[8,36])
        self.assertEqual([int(res[m]['five_aligned']) for m in ['baseline','lines','cnn']],[0,0,18])
