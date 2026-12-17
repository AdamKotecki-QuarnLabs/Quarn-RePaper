import csv
import gzip
from pathlib import Path
import unittest
import numpy as np
from rollback_s07b import proposals,canonical
from cache_s08h import Pool,Ranking
from run_s08h import exact,targets,around,classify
from neighbours_s08h import corners,variants
from distance_s08h import remote
from report_s08h import read,main_tables,corner_tables

ROOT=Path(__file__).parent/'docs'/'S08h'


class Interventions(unittest.TestCase):
    def setUp(self):
        self.a,self.b=np.arange(0,36,2).reshape(2,3,3)

    def test_positions(self):
        self.assertEqual(list(targets([self.a,self.b])),[(0,1,1),(1,1,1)])
        self.assertEqual(len(list(corners([self.a,self.b]))),8)
        self.a[0,0]=-1
        self.assertEqual(len(list(corners([self.a,self.b]))),7)
        self.b[1,1]=-1
        self.assertFalse(list(corners([self.a,self.b])))

    def test_drop_masks(self):
        self.assertEqual(variants(self.a,self.b,1,1,1,-1),[(4,),(4,14),(4,10),(4,10,14)])

    def test_remote(self):
        g=np.arange(98,step=2).reshape(7,7)
        g[0,:]=-1
        for t in range(10):
            a=remote(g,3,3,t,0,1)
            self.assertEqual(len(set(a)),2)
            self.assertEqual(a,remote(g,3,3,t,0,1))
            for k in a:
                self.assertIn(2*k,g)
                self.assertGreaterEqual(abs(k//7-3)+abs(k%7-3),3)

    def test_faces(self):
        edges={canonical(0,6,27),canonical(1,27,14)}
        self.assertEqual(around(edges,self.a,1,1),[27,-1,-1,27])
        self.assertEqual(classify([27,-1,-1,27],8,26),'other')
        self.assertEqual(classify([26,-1,-1,26],8,26),'foreign')
        self.assertEqual(classify([8,8,-1,-1],8,26),'partial')
        self.assertEqual(classify([8,26,8,26],8,26),'conflict')
        self.assertEqual(classify([-1]*4,8,26),'open')

    def test_tied_rankings(self):
        rng=np.random.default_rng(42)
        for k in range(4):
            for m in (3,17,100):
                matrices=rng.integers(1,m,(2,20,20)).astype(float)
                gone=np.repeat(np.arange(10)<k,2)
                rank=Ranking(matrices,3)
                matrices[:,gone,:]=np.inf
                matrices[:,:,gone]=np.inf
                self.assertEqual(rank.proposals(gone),proposals(matrices))

    def test_exclusions(self):
        x=np.random.default_rng(7).integers(0,256,(24,48,36),dtype=np.uint8)
        pool=Pool(x,3)
        for bad in [(-1,),(12,),(1,2,3,4)]:
            with self.assertRaises(ValueError):
                pool.solve(bad)
        for drop in [(),(1,),(8,2),(5,10,0),()]:
            self.assertEqual(pool.solve(drop),exact(x,drop))

    def test_main(self):
        with gzip.open(ROOT/'attempts.csv.gz','rt') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),26080)
        summary,changes=main_tables(rows)
        self.assertEqual([r['state_own'] for r in summary],[224,235,0,0,135,140,0,0])
        self.assertEqual(sum(r['state_foreign'] for r in summary),0)
        for name,data in [('main',summary),('changes',changes)]:
            self.assertEqual([{k:str(v) for k,v in r.items()} for r in data],read(ROOT/(name+'.csv')))
        with self.assertRaises(ValueError):
            main_tables(rows[:-1])

    def test_neighbours(self):
        with gzip.open(ROOT/'corners.csv.gz','rt') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),9634)
        counts,hits=corner_tables(rows)
        self.assertEqual([r['full'] for r in counts],[0,0,5,13,0,0,0])
        self.assertEqual(hits,read(ROOT/'events.csv'))
        self.assertEqual([r['foreign_links'] for r in read(ROOT/'control.csv')],list('2000000'))
        self.assertEqual(sum(int(r['complete']) for r in read(ROOT/'examples.csv')),12)


class Evidence(unittest.TestCase):
    def test_two_origins(self):
        from forms_s08f import sheet
        from PIL import Image
        from unittest.mock import patch
        from PIL import ImageDraw
        for c,number in [(30,'432076'),(31,'208788')]:
            with patch.object(ImageDraw.ImageDraw,'text') as draw:
                sheet(0,c,0)
                labels={xy:label for (xy,label),kw in draw.call_args_list}
                self.assertEqual(labels[596,436],number)
        expected=sheet(0,31,0)[400:800,540:720].copy()
        donor=sheet(0,30,0)[400:600,540:630]
        with Image.open(ROOT/'case_03_original_0.png') as ref:
            np.testing.assert_array_equal(expected,np.asarray(ref))
        expected[:200,:90]=donor
        with Image.open(ROOT/'case_03_actual_0.png') as actual:
            np.testing.assert_array_equal(expected,np.asarray(actual))
        self.assertEqual((ROOT/'case_03_actual_1.png').read_bytes(),
                         (ROOT/'case_03_original_1.png').read_bytes())
