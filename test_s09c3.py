import unittest,json
from collections import Counter
import eval_s09c3 as ev
from trial_s09c3 import OUT,sha

class Trials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=ev.read('key.csv')
        cls.tasks=ev.read('choices.csv')
        cls.res=json.loads((OUT/'results.json').read_text())
    def test_hashes(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,path=line.split()
            self.assertEqual(h,sha(OUT.parents[1]/path))
    def test_shuffle(self):
        self.assertEqual(list(range(1,4313)),[int(r['label']) for r in self.rows])
        tags={(r['doc'],r['piece']) for r in self.rows}
        self.assertEqual(len(tags),4312)
        self.assertEqual(len({t[0] for t in tags}),10)
        self.assertEqual(len({t[1] for t in tags}),453)
        self.assertEqual(sum(int(r['ink'])>=100 for r in self.rows),2782)
    def test_hidden(self):
        self.assertEqual(Counter(t['doc'] for t in self.tasks),{str(i):4 for i in range(1,11)})
        self.assertEqual(Counter(t['doc'] for t in self.tasks if t['truth']=='-'),{str(i):1 for i in range(1,11)})
    def test_local_key(self):
        used=set()
        for row in self.tasks:
            pairs=[self.rows[int(row[j])-1] for j in ('left','right',*'ABCDE')]
            l,r,*opts=pairs
            self.assertEqual(r['doc'],l['doc'])
            self.assertNotEqual(l['piece'],r['piece'])
            self.assertEqual({r['piece']},{o['piece'] for o in opts})
            self.assertEqual(len({o['doc'] for o in opts}),5)
            self.assertEqual(''.join(j for j in 'ABCDE' if row[j]==row['right']) or '-',row['truth'])
            self.assertFalse(used.intersection((l['piece'],r['piece'])))
            used.update([l['piece'],r['piece']])
    def test_strict(self):
        self.assertEqual(ev.labels('A 1 1 3\nB 3 4 6\nX -1:2',4),(['A','.','.','B'],[3,6]))
        with self.assertRaises(AssertionError):ev.decisions('1 C+\n1 C+')
    def test_rejection(self):
        out=ev.measure(['A','B','-','-','C'],['A+','B-','C-','D+','D+'])
        self.assertEqual([out[k] for k in ('top','hit','wrong','correct_decisions','present_rejected','missing_rejected')],[2,1,2,2,1,1])
    def test_control(self):
        self.assertEqual(self.res['control']['origins'],{'D002':7})
        self.assertEqual(self.res['control']['assigned'],0)
        self.assertEqual(self.res['contacts'],{'X':7553,'Y':3606})
    def test_scores(self):
        rows=ev.read('comparison.csv')
        for k in ('astra','terra','pixel','both','astra_pixel','terra_pixel'):
            v=ev.measure([r['truth'] for r in rows],[r[k] for r in rows])
            self.assertEqual(v,self.res['local'][k])
            self.assertEqual(v['accepted'],v['hit']+v['wrong'])
            self.assertEqual(v['hit']+v['missing_rejected'],v['correct_decisions'])
        for t in ('astra','terra'):
            s=self.res[t]['sorting']['all']
            self.assertEqual(s['correct']+s['wrong']+s['refused'],4312)
            text=(OUT/(t+'_e.txt')).read_text()
            self.assertEqual(len(ev.prior.edges(text)),self.res[t]['joins']['XY']['proposed'])
    def test_exact_patches(self):
        item=json.loads((OUT/'audit.json').read_text())
        self.assertEqual(item,dict(previews=200,misplaced_pixels=0,identical_to_original=30,different=170))
        row=self.tasks[9]
        self.assertEqual([self.rows[int(row[k])-1]['doc'] for k in ('left','E','right')],['P03','P06','P03'])
        self.assertEqual(row['truth'],'-')
    def test_strata(self):
        item=json.loads((OUT/'slots.json').read_text())
        for k,v in item['all'].items():
            self.assertEqual(v,item['ink'][k]+item['faint'][k])
        self.assertEqual(item['all']['total'],self.res['contacts']['X'])
    def test_split(self):
        s=self.res['astra']['sorting']
        self.assertEqual(sum(sum(row[:-1])>0 for row in s['table']),2)
        self.assertEqual(sum(max(col) for col in list(zip(*s['table']))[:-1]),s['all']['assigned'])
        self.assertEqual(s['all']['correct'],43)
        self.assertEqual([int(i['oriented']) for i in ev.read('astra_pairs.csv')][:4],[1]*4)
