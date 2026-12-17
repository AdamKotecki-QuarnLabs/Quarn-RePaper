import unittest,json
from score_s09c2 import OUT,sha,read,physical,simulated,score_groups,evaluate,edges
from basket_s09c2 import parse
class BasketTrial(unittest.TestCase):
    def test_strict_ids(self):
        a,b=parse('1 AA.A\n21 BBBBBBBBBBBBBBBBBBBB\n41 A\n41 B',41)
        self.assertEqual(b,[1,41])
        self.assertEqual(a[20:22],['B','B'])
        self.assertEqual(len(a),41)
    def test_names_and_refusal(self):
        rows=[dict(doc=d,ink=120) for d in 'AABBCC']
        scores,ok=score_groups(rows,list('BBCC.A'),[])
        self.assertEqual(scores['all']['correct'],5)
        self.assertEqual(scores['all']['refused'],1)
        self.assertEqual(scores['mapping'],{'B':'A','C':'B','A':'C'})
        self.assertEqual(scores['ari_assigned'],1)
    def test_physical(self):
        r=read('a_key.csv')
        s,target,points=physical(r)
        self.assertEqual(len(points),64)
        self.assertEqual(len(target),66)
        result=evaluate('a',r,{})
        self.assertEqual(result['X']['target'],39)
    def test_scans_and_rotations(self):
        b=read('b_key.csv');c=read('c_key.csv')
        self.assertEqual(len(b),405)
        self.assertEqual(len(c),1231)
        def docs(rows):
            return sorted((r['piece'],r['ink'],r['area']) for r in rows if r['doc']=='D002')
        self.assertEqual(docs(b),docs(c))
        sign,target=simulated(b)
        self.assertEqual(len(target),1028)
        self.assertEqual(edges('X 13:-1 13:-1 -13:1\nY -9:-1'),
                         {('X',13,1):{(0,1),(1,0)},('Y',9,1):{(1,1)}})
    def test_locked(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(sha(OUT.parents[1]/f),h)
    def test_group_integrity(self):
        rows=read('c_key.csv')
        g,rejected=parse((OUT/'c_response.txt').read_text())
        self.assertEqual(rejected,[])
        result,ok=score_groups(rows,g,rejected)
        self.assertEqual(result,json.loads((OUT/'results.json').read_text())['sorting'])
        self.assertEqual((ok.sum(),len(g),g.count('.')),(787,1231,430))
        all_docs={r['doc'] for r in rows}
        self.assertEqual(len(all_docs),3)
        common=json.loads((OUT/'control.json').read_text())
        self.assertEqual((common['common'],common['agent'],common['style']),(796,783,458))
    def test_no_loss_in_counts(self):
        rows=read('dark.csv')
        for r in rows:
            self.assertEqual(int(r['present']),sum(int(r[k]) for k in ('correct','wrong','abstain')))
            self.assertLessEqual(int(r['present']),int(r['total']))
        for k in ('correct','wrong','abstain'):
            self.assertEqual(sum(int(b['ink']) for b,c in zip(read('c_key.csv'),read('sorted.csv'),strict=True)
                                 if ('abstain' if c['group']=='.' else 'correct' if c['correct']=='1' else 'wrong')==k),
                             next(int(r[k]) for r in rows if r['doc']=='all' and r['threshold']=='150'))
    def test_bad_fragment(self):
        from hole_s09c2 import audit
        self.assertEqual(audit(),json.loads((OUT/'hole.json').read_text()))
    def test_scored_pairs(self):
        data=json.loads((OUT/'results.json').read_text())
        for t in 'abc':
            rows=read(t+'_pairs.csv')
            self.assertEqual(len(rows),data[t]['XY']['proposed'])
            self.assertEqual(sum(int(v['oriented']) for v in rows),data[t]['XY']['oriented'])
            self.assertTrue(all(int(v['oriented'])<=int(v['pair'])<=int(v['same_group']) for v in rows))
        self.assertEqual(data['c']['same_group_target'],1961)
