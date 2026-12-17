"""Integrity checks on real observations. No generated document images."""
from collections import defaultdict
from pathlib import Path
import csv,gzip,json,hashlib,unittest
from assess_s08i import FIELDS,evaluate,localize
from report_s08i import summary,load
from freeze_s08i import ROOT,digest

D=ROOT/'S08i'


class RealPairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=load(D/'pages.csv')
        cls.strips=load(D/'strips.csv')
        cls.bands=defaultdict(list)
        with gzip.open(D/'bands.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                cls.bands[r['group'],r['doc']].append({k:int(v) if k in FIELDS else float(v)
                                for k,v in r.items() if k not in ('group','doc')})
        cls.manifest=gzip.decompress((D/'frozen.json.gz').read_bytes())
        cls.data=json.loads(cls.manifest)

    def test_locked(self):
        for line in (D/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(h,digest(ROOT.parent/f))
        self.assertIn(hashlib.sha256(self.manifest).hexdigest(),(D/'criteria.md').read_text())

    def test_all_pages(self):
        self.assertEqual(len(self.data),120)
        self.assertEqual(len(self.strips),2799)
        self.assertEqual(len(self.bands),120)
        self.assertEqual(len(set(r['sha256'] for r in self.data)),120)
        for page,h in zip(self.data,load(D/'hashes.csv'),strict=True):
            self.assertEqual(page['sha256'],h['sha256'])
            self.assertEqual(sorted(page['order']),list(range(1,1+len(page['geometry']))))

    def test_replay(self):
        got=[]
        for r,p in zip(self.data,self.pages,strict=True):
            result,out=evaluate(r,self.bands[r['group'],r['doc']])
            self.assertEqual({k:str(v) for k,v in result.items()},p)
            got.extend({k:str(v) for k,v in s.items()} for s in out)
        self.assertEqual(got,self.strips)

    def test_no_index_leak(self):
        for r in self.data:
            items=self.bands[r['group'],r['doc']]
            x=localize(items,len(r['order']))[0]
            y=localize([dict(s,strip=-1) for s in reversed(items)],len(r['order']))[0]
            self.assertEqual([i[0] for i in x],[i[0] for i in y])

    def test_partial(self):
        self.assertEqual(localize([],4)[0],[(None,[])]*4)
        one=[r for r in self.bands['D2','D001'] if r['band']==2]
        self.assertTrue(all(x is None for x,_ in localize(one,26)[0]))

    def test_totals(self):
        s=summary(self.pages,self.strips)
        self.assertEqual(s,json.loads((D/'results.json').read_text())['all'])
        self.assertEqual(s['consistent']+s['conflict']+s['unknown'],2679)
        self.assertEqual((s['index_ok'],s['located']),(104,2121))

    def test_disputed_order(self):
        s=[r for r in self.strips if r['group']=='D3' and r['doc']=='D049'][18:22]
        self.assertEqual([r['strip'] for r in s],['19','21','20','22'])
        self.assertTrue(all(r['next_image']=='consistent' and r['next_index_ok']=='0' for r in s[:3]))
        self.assertEqual(sum(r['next_image']=='conflict' for r in self.strips if r['group']=='D2' and r['doc']=='D001'),9)

    def test_whole(self):
        for r,p in zip(load(D/'whole.csv'),self.pages,strict=True):
            self.assertEqual((p['group'],p['doc']),(r['group'],r['doc']))
            for label in ('ref','rec'):
                if r['registered']=='1':
                    self.assertEqual(round(100*int(r[label+'_supported'])/int(r[label+'_dark']),2),
                                     float(r[label+'_pct']))
                else:
                    self.assertEqual(r[label+'_pct'],'')
