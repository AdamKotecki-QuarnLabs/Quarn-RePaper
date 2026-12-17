"""Frozen results, split controls and consistency checks. No external scans needed."""
from pathlib import Path
import hashlib,unittest
import numpy as np
from edges_s09a import read,OUT,features
from cnn_s09a import inputs,models,net,torch

class Pilot(unittest.TestCase):
    def test_hashes(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest(),h)
    def test_units(self):
        a=np.full((438,72),255,dtype='uint8')
        b=features(a)
        self.assertEqual(b,features(a>0))
        self.assertAlmostEqual(b['width'],4.572)
        self.assertAlmostEqual(b['length'],27.813)
        self.assertTrue(all(b[k]==0 for k in ('tip1','side32','reversals','correlation')))
    def test_fair(self):
        r=read(OUT/'features.csv')
        s=[p for p in r if p['mode']=='profile']
        b=[p for p in r if p['mode']=='matched']
        self.assertEqual((len(r),len(s),len(b)),(1497,727,727))
        for x,y in zip(s,b):
            self.assertEqual((x['region'],x['seed'],x['length']),(y['region'],y['seed'],y['length']))
            self.assertLessEqual(abs(float(x['width'])-float(y['width'])),.031751)
        self.assertEqual(sum(float(v['gap_profile'])<float(v['gap_matched']) for v in read(OUT/'summary.csv')[2:]),7)
    def test_dust(self):
        audit={v['profile']:int(v['pieces']) for v in read(OUT.parent/'S09/audit.csv') if v['mode']=='clean'}
        for v in read(OUT/'dust.csv'):
            self.assertEqual(int(v['inside'])+int(v['on_frame']),int(v['tiny']))
            self.assertEqual(int(v['total_area_px']),8316000)
            if float(v['angle']):
                self.assertEqual(audit[v['mode']],int(v['total']))
    def test_inputs(self):
        a=(np.arange(59,dtype="f")[None,:]%7)-3
        b=-a[:,::-1]+135
        s,f=inputs(a,b)
        self.assertTrue(np.allclose(s,0,atol=2e-5))
        self.assertEqual(f.shape,(1,5,51))
        self.assertTrue(np.allclose(f,inputs(a+100,b-100)[1],atol=2e-5))
        large=np.arange(59,dtype='f')[None,:]**2
        self.assertTrue(np.allclose(inputs(large,-large[:,::-1]+135)[0],0,atol=1.e-4))
        for m in models():
            self.assertEqual(sum(p.numel() for p in m.parameters()),2113)
            self.assertTrue(torch.isfinite(m(torch.from_numpy(f))).all())
        with np.load(OUT/'d2.npz',allow_pickle=False) as z:
            net().load_state_dict({k:torch.from_numpy(z[k]) for k in z.files})
    def test_ends(self):
        p=read(OUT/'splits.csv')
        self.assertTrue({v['seed'] for v in p if v['group']=='train'}.isdisjoint(
            {v['seed'] for v in p if v['group']=='check'}))
        self.assertEqual(sum(int(v['pairs']) for v in p if v['group']=='train'),1788)
        r=read(OUT/'ranks.csv')
        previous=read(OUT.parent/'S08l2/pairs.csv')
        for v in r:
            if v['seed']=='real':
                a=previous[int(v['pair'])]
                self.assertEqual(v['shape'],a['shape_up' if int(v['direction']) else 'shape_down'])
            for k in ('plain','shape','jitter'):
                self.assertTrue(1<=int(v[k])<=376)
        for t in read(OUT/'transfer.csv'):
            q=[v for v in r if (v['seed']!='real' if t['group']=='sim' else v['seed']==t['group'])]
            self.assertEqual(len(q),int(t['queries']))
            for name,n in [('first',1),('top5',5),('top10',10)]:
                self.assertEqual(int(t[name]),sum(int(v[t['method']])<=n for v in q))
    def test_physical(self):
        training=read(OUT/'d2_windows.csv')
        self.assertNotIn('D002',{r['doc'] for r in training})
        self.assertEqual(len(training),2415)
        r=read(OUT/'d3_ranks.csv')
        self.assertEqual(len(r),len({(p['doc'],p['pos']) for p in r}))
        self.assertEqual(len(set(p['doc'] for p in r)),86)
        for t in read(OUT/'d3_summary.csv'):
            self.assertEqual(int(t['first']),sum(p[t['method']]=='1' for p in r))
            self.assertEqual(int(t['first'])-239,int(t['wins'])-int(t['losses']))
    def test_extra(self):
        trace=read(OUT/'warmup_ranks.csv')
        ref=read(OUT/'d3_ranks.csv')
        for row in read(OUT/'warmup.csv'):
            sub=[v for v in trace if v['seed']==row['seed']]
            self.assertEqual([(v['doc'],v['pos'],v['y']) for v in sub],[(v['doc'],v['pos'],v['y']) for v in ref])
            self.assertEqual(sum(v[row['regime']]=='1' for v in sub),int(row['first']))
