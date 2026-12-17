import unittest, hashlib, json
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from prepare_s09d import OUT,read,permutation
from rank_s09d import networks,window,features,align
from score_s09d import decide
from profiles_s09c import window as oldwindow
from model_s09b import features as previous_features
class PhysicalAlignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metrics={r['mode']:r for r in read(OUT/'metrics.csv')}
        cls.rows=read(OUT/'decisions.csv')
    def test_digest(self):
        for file in ('pre','darpa_pre','darpa_frozen','locked'):
            for r in (OUT/(file+'.sha256')).read_text().splitlines():
                h,f=r.split()
                self.assertEqual(hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest(),h)
    def test_d3_no_id(self):
        for num in range(1,101):
            self.assertEqual(sorted(permutation(num,4,22)),list(range(22)))
        self.assertNotEqual(permutation(42,4,23).tolist(),permutation(42,5,23).tolist())
    def test_offset_sign(self):
        a=np.random.default_rng(29).normal(size=3356).astype('f')
        for d in (-100,-26,0,9,100):
            for y in (None,172,2124,3021):
                lag,cc=align(a,np.roll(a,d),y)
                self.assertEqual(lag,d)
                self.assertGreater(cc,.999)
    def test_input_equivalence(self):
        a,b=np.random.default_rng(7).normal(size=(2,3,4,501))
        for d in [-121,-6,0,6,121]:
            l=window(a,d)
            r=window(b,d)
            np.testing.assert_array_equal(l,oldwindow(a[:,:,97:-97],d))
            np.testing.assert_array_equal(features(l,r).numpy(),previous_features(l,r).numpy())
    def test_model_load(self):
        models=networks(OUT.parent/'S09b/weights.npz')
        self.assertEqual(len(models),3)
        self.assertFalse(any(m.training for m in models))
    def test_coherent_shift(self):
        x=np.zeros((2,5,3));x[0,0,0]=10;x[1,1,0]=10;x[:,:,1]=3
        self.assertEqual(decide(x,[0,1],5,1)[0],1)
        x[0,2,2]=np.nan
        self.assertEqual(decide(x,[0,1],5,1)[4],4)
        x[0,0,2]=np.nan
        self.assertEqual(decide(x,[0,1],5,1)[0],-1)
    def test_tied(self):
        r=decide(np.ones((1,5,16)),[0],5,4)
        self.assertEqual((r[1],r[3]),(0,16))
    def test_regression(self):
        for mode in set(r['mode'] for r in self.rows):
            data=[r for r in self.rows if r['mode']==mode]
            self.assertEqual(len(data),1045)
            self.assertEqual(len(set(r['doc'] for r in data)),86)
            self.assertEqual(sum(int(r['choices']) for r in data),23171)
            self.assertTrue(all(int(r['source'])+1==int(r['target']) for r in data))
            m=self.metrics[mode]
            self.assertEqual(sum(r['rank']=='1' for r in data),int(m['first']))
            self.assertEqual(sum(int(r['rank'])<=5 for r in data),int(m['top5']))
            self.assertEqual(sum(int(r['accepted']) for r in data),int(m['accepted']))
            self.assertEqual(sum(int(r['hidden']) for r in data),int(m['hidden']))
            self.assertEqual(sum(r['rank']!='1' and r['accepted']=='1' for r in data),int(m['wrong']))
    def test_paired(self):
        for c in read(OUT/'changes.csv'):
            a,b=(int(self.metrics[c[t]]['first']) for t in ('mode','versus'))
            self.assertEqual(a-b,int(c['won'])-int(c['lost']))
        data=[r for r in read(OUT/'audit.csv') if r['mode']=='pair5']
        self.assertEqual(sum(abs(int(r['residual']))<=2 for r in data),995)
        self.assertEqual(sum(r['usable']=='1' for r in data),258)
        self.assertEqual([(r['doc'],r['pred']) for r in data if r['rank']!='1' and r['accepted']=='1'],[('D053','18')])
    def test_control(self):
        data=read(OUT/'control.csv')
        r=json.loads((OUT/'control.json').read_text())
        self.assertEqual(sum(int(t['changed']) for t in data),r['left_changed'])
        self.assertEqual(sum(t['same_pixels']=='1' for t in data),r['first'])
    def test_lists(self):
        for mode in ('soft','outline'):
            fit=defaultdict(list)
            for r in read(OUT/(mode+'.csv')):
                self.assertNotEqual(r['src'],r['dst'])
                if int(r['rank']):fit[r['src']].append(r['dst'])
            self.assertEqual(len(fit),189)
            self.assertTrue(all(len(set(v))==len(v)==5 for v in fit.values()))
    def test_reference(self):
        data=read(OUT/'darpa_pairs.csv')
        for r in read(OUT/'darpa.csv'):
            q=[v for v in data if r['mode']==v['mode'] and v['axis'] in r['axis']]
            self.assertEqual(len(q),int(r['n']))
            for k,label in [('rank','five'),('side_rank','side_five')]:
                self.assertEqual(sum(int(v[k])>0 for v in q),int(r[label]))
        self.assertEqual(sum(int(t['rank'])>0 for t in data if t['mode']=='soft'),18)
