import gzip,hashlib,json,unittest
from report_s08k import OUT,load,tables,proposals
from rows_s08k import decide,rotated,MODES


class RealScans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=gzip.decompress((OUT/'locked.json.gz').read_bytes())
        cls.data=json.loads(cls.raw)

    def test_lock(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '12b5de5439d72ebfeaf20e15617ffa9673a7213efe0c7ed6ff51934d129f60e5')
        for line in (OUT/'code.sha256').read_text().splitlines():
            check,path=line.split()
            self.assertEqual(hashlib.sha256((OUT.parents[1]/path).read_bytes()).hexdigest(),check)

    def test_inventory(self):
        self.assertEqual(len(self.data),120)
        self.assertEqual(len({(r['group'],r['doc']) for r in self.data}),120)
        self.assertEqual(sum(len(r['order']) for r in self.data),2799)
        self.assertEqual(sum(len(r['images']) for r in self.data),140)
        for r in self.data:
            self.assertEqual(sorted(r['order']),list(range(1,1+len(r['joints']))))
            self.assertEqual(set(map(int,r['images'])),set(proposals(r).values()))

    def test_decisions(self):
        for r in self.data:
            for m in MODES:
                v=[j['main' if m=='free' else m] for j in r['joints']]
                self.assertEqual(decide(v,m=='free'),r['choices'][m])
                k=r['choices'][m]['shift']
                self.assertEqual(rotated(rotated(r['order'],k),-k),r['order'])

    def test_full_replay(self):
        pages,summary,ranks=tables(self.data)
        for name,rows in [('pages',pages),('summary',summary),('rank',ranks),
                          ('changes',[r for r in pages if r['shift']])]:
            self.assertEqual(load(OUT/(name+'.csv')),[{k:str(v) for k,v in r.items()} for r in rows])
        self.assertEqual(len(ranks),8)
        self.assertEqual([r['index_ok'] for r in summary],[104,105,97,104,104,105])
        main=summary[1]
        self.assertEqual([main[k] for k in ('fixed','lost','index_good','pages_consistent')],[1,0,2645,25])
        self.assertEqual({p['doc']:p['delta_ref'] for p in pages if p['method']=='main' and p['shift']},
                         {'D010':1.38,'D028':13.54,'D074':-10.38})

    def test_qc(self):
        self.assertEqual([(r['group'],r['doc'],r['shift']) for r in load(OUT/'whole.csv')
                          if not int(r['registered'])],[('D3','D016','6')])
        rows=load(OUT/'shuffle.csv')
        self.assertEqual(len(rows),120)
        self.assertTrue(all(r['unchanged']==r['permutations']=='100' for r in rows))
