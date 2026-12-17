from pathlib import Path
import tempfile,unittest,json,csv
import numpy as np
from score_s09c4 import OUT,sha,expected,table
from search_s09c4 import write,boundary,load
from PIL import Image

class BlindLists(unittest.TestCase):
    def get(self,name):
        return json.loads((OUT/(name+'.json')).read_text())
    def test_hashes(self):
        for file in ('pre','extra'):
            for line in (OUT/(file+'.sha256')).read_text().splitlines():
                h,p=line.split()
                self.assertEqual(sha(OUT.parents[1]/p),h)
    def test_reversal(self):
        a=dict(x=1,y=5,w=12,h=140,flip=0)
        b=dict(x=11,y=85,w=15,h=126,flip=1)
        self.assertEqual(expected(a,b,'x',0,1),('R',1,10,80))
        self.assertEqual(expected(b,a,'x',1,1),('R',1,13,66))
        self.assertEqual(expected(a,b,'y',0,1)[:2],('B',1))
    def test_groups(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            m=np.zeros((18,10,2),'uint8');m[:,1:7,1]=255;m[...,0]=100
            Image.fromarray(m,'LA').save(root/'0001.png')
            m[...,0]=25
            Image.fromarray(m[::-1,::-1],'LA').save(root/'0002.png')
            v,g=load(root)
            self.assertEqual(g[0][1],[(1,0),(2,1)])
            l,r=boundary(g[0][0])
            self.assertTrue(np.all(l==1) and np.all(r==7))
    def test_ranks(self):
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'trial.csv'
            write({1:[(1,k,'R',0,1,1) for k in range(2,9)]+[(.5,9,'B',1,1,9)]},1,f)
            d=table(f)
            self.assertEqual(len(d),6)
            self.assertEqual({q['last'] for q in d[:5]},{'7'})
            self.assertEqual(int(d[-1]['rank']),8)
            self.assertEqual(int(d[-1]['side_rank']),1)
    def test_denominators(self):
        for f in ('results','reciprocal'):
            for a in self.get(f).values():
                self.assertEqual(a['queries']['n'],4312)
                self.assertEqual(a['queries']['with_target'],4309)
                self.assertEqual(a['queries']['returned'],21560)
                self.assertEqual(a['all']['total'],22318)
                self.assertEqual(a['x_ink']['total'],8246)
                for k,v in a['all'].items():
                    self.assertEqual(v,a['x'][k]+a['y'][k])
                    self.assertEqual(v,a['all_ink'][k]+a['all_faint'][k])
                    self.assertEqual(v,sum(p[k] for p in a['by_page'].values()))
    def test_counts(self):
        for f in ('results','reciprocal'):
            for a in self.get(f).values():
                for k in ('hit5','safe5','side5','safe_side5'):
                    v=a['pieces_'+k]
                    self.assertEqual(sum(v['distribution'].values()),4312)
                    self.assertEqual(v['found'],4312-v['distribution']['0'])
                    self.assertEqual(sum(int(j)*n for j,n in v['distribution'].items()),a['all'][k])
                    self.assertEqual(sum(a['undirected'][k].values()),11159)
                    self.assertEqual(sum(int(j)*n for j,n in a['undirected'][k].items()),a['all'][k])
                self.assertLessEqual(a['all']['safe5'],a['all']['hit5'])
                self.assertLessEqual(a['all']['hit5'],a['all']['side5'])
    def test_controls(self):
        d=self.get('reciprocal')['plates']
        self.assertEqual(d['all']['aligned5'],d['all']['hit5'])
        self.assertEqual(d['overall_mutual1'],{'good':658,'proposed':674})
        self.assertEqual(d['prior40']['hit5'],32)
        self.assertEqual(self.get('scramble')['pieces_safe'],3175)
    def test_physical(self):
        a=self.get('physical')
        self.assertEqual(a['mutual']['tiles_with_candidates'],0)
        b=self.get('balanced')
        self.assertEqual(b['XY']['directed'],132)
        self.assertEqual(b['XY']['rank5'],3)
        self.assertEqual(b['XY']['side_rank5'],21)
