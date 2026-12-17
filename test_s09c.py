"""Regression tests for scoring, the refusal policy and the independent photo key."""
import unittest,json,csv,hashlib
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from score_s09c import OUT,read,threshold,combine,confidence,folds
from tray_s09c import prepare,inputs,evaluate

class S09cTests(unittest.TestCase):
    def test_hashes(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest(),h)
    def test_threshold(self):
        a=np.arange(1,101,dtype='d')
        self.assertEqual(threshold(a,np.ones(100,bool),a),100.)
        self.assertEqual(threshold(a,np.ones(100,bool),np.zeros(100)),1.)
        self.assertTrue(np.isinf(threshold(np.ones(100),a>8,np.zeros(100))))
        self.assertEqual(confidence(np.ones(4))[1],0)
        self.assertLess(confidence(np.array([-2.,-3.]))[1],0)
    def test_common_shift(self):
        s=np.zeros((5,5,3))
        s[0,1,1]=10
        s[1,3,1]=10
        s[:,2,2]=3
        v,n=combine(s,'five_search',0)
        np.testing.assert_array_equal(v,[0,2,3])
        self.assertEqual(n,5)
        s[3,0,0]=np.nan
        self.assertEqual(combine(s,'five',0)[1],4)
    def test_pages_and_controls(self):
        rows=read(OUT/'decisions.csv')
        base=read(OUT.parent/'S09a/d3_ranks.csv')
        f=folds(np.array([r['doc'] for r in base]))
        self.assertEqual(len(rows),9*1045)
        cuts=read(OUT/'thresholds.csv')
        for r in read(OUT/'metrics.csv'):
            rr=[t for t in rows if (t['mode'],t['shift'])==(r['mode'],r['shift'])]
            self.assertEqual(len(rr),1045)
            for x,b,k in zip(rr,base,f):
                self.assertEqual(int(x['fold']),k)
                self.assertTrue(all(x[t]==b[t] for t in ('doc','pos','y','choices')))
            right=np.array([v['rank']=='1' for v in rr])
            a=np.array([float(v['confidence']) for v in rr])
            z=np.array([float(v['no_mate_confidence']) for v in rr])
            limits=np.zeros(len(f))
            for t in cuts:
                if t['mode']!=r['mode']:continue
                ix=f==int(t['fold'])
                limits[ix]=float(t['threshold'])
                if r['shift']=='0':
                    self.assertEqual(limits[ix][0],threshold(a[~ix],right[~ix],z[~ix]))
            self.assertEqual(right.sum(),int(r['first']))
            self.assertEqual((a>=limits).sum(),int(r['accepted']))
            self.assertEqual((z>=limits).sum(),int(r['false_absent']))
            self.assertEqual(((a>=limits)&~right).sum(),int(r['wrong']))
    def test_original_error(self):
        rows=[r for r in read(OUT/'decisions.csv') if r['mode']=='five' and r['shift']=='0' and r['accepted']=='1' and r['rank']!='1']
        self.assertEqual([(r['doc'],r['pos'],r['rank']) for r in rows],[('D077','7','2')])

class TrayTests(unittest.TestCase):
    def setUp(self):
        td=TemporaryDirectory()
        self.addCleanup(td.cleanup)
        d=self.root=Path(td.name)
        positions={i:{} for i in [1,2,3]}
        (d/'tray.json').write_text(json.dumps(dict(A_positions=positions,B_positions_in_A_coords=positions)))
        (d/'pairs.csv').write_text('a,b,decision\n1,2,candidate\n2,1,candidate\n3,3,candidate\n')
        for k in 'AB':
            for i in positions:
                (d/f'{k}_{i:04d}.png').write_bytes(f'{k}{i}'.encode())
        self.tag,self.names,_=inputs(d)
    def score(self,labels):
        p=self.root/'key.json'
        p.write_text(json.dumps(dict(batch=self.tag,labels=[labels[(0 if i[0]=='A' else 3)+int(i[-1])-1] for i in self.names])))
        return evaluate(self.root,p)[0]
    def test_hidden_and_wrong(self):
        prepare(self.root)
        html=(self.root/'kontrola.html').read_text()
        self.assertNotIn('candidate',html)
        self.assertNotIn('A_0001',html)
        self.assertEqual(self.score('123123')['wrong'],2)
        self.assertEqual(self.score('123213')['correct'],3)
        s=self.score('123?1*')
        self.assertEqual((s['correct'],s['wrong'],s['unverified'],s['verifiable_pairs']),(1,0,2,1))
    def test_incomplete_or_duplicate(self):
        for labels in ('113123',['','1','2','3','2','1']):
            with self.assertRaises(ValueError):self.score(labels)
    def test_different_batch(self):
        (self.root/'B_0001.png').write_bytes(b'changed')
        with self.assertRaises(ValueError):self.score('123213')
