import unittest
from collections import Counter
import numpy as np
from audit_s09h import OUT, read, group, stage, STAGES, verify
from replay_s09h import peaks, LAG

class TestLongContacts(unittest.TestCase):
    def setUp(self):
        self.d=read(OUT/'directions.csv')
        self.p=read(OUT/'pairs.csv')

    def test_hashes(self):
        for label in ('pre','results'):
            verify(label+'.sha256',OUT.parents[1])

    def test_peak_distance(self):
        s=np.full((2,len(LAG)),-np.inf)
        s[0,[0,44,45,-1]]=[4,3,2,1]
        y,_=peaks(s)
        self.assertEqual(y.tolist(),[[-340,-295,340],[999]*3])

    def test_reciprocal(self):
        self.assertEqual(len(self.d),78)
        self.assertEqual(len(self.p),39)
        self.assertEqual(len({(r['a'],r['b']) for r in self.p}),39)
        for f,b,p in zip(self.d[::2],self.d[1::2],self.p,strict=True):
            self.assertEqual((f['src'],f['dst']),(b['dst'],b['src']))
            self.assertEqual((p['a'],p['b']),(f['src'],f['dst']))
            self.assertEqual(f['error'],b['error'])
            self.assertEqual(p['stage'],max(f['stage'],b['stage'],key=STAGES.index))

    def test_first_failure(self):
        for r in self.d:
            self.assertGreaterEqual(int(r['max_rows_near']),155)
            self.assertEqual(stage(int(r['raw_rank']),int(r['admissible']),abs(float(r['error']))*.21<=6,
                     int(r['turn_won']),int(r['side_rank']),int(r['rank'])),r['stage'])
            if r['stage']=='turn':self.assertGreaterEqual(int(r['piece_rank']),27)
        self.assertEqual(Counter(r['stage'] for r in self.d),dict(vertical=12,turn=13,side=32,budget=4,hit=17))
        self.assertEqual(Counter(r['stage'] for r in self.p),dict(vertical=6,turn=1,side=21,budget=2,hit=9))

    def test_alternatives(self):
        self.assertEqual(Counter(r['peak'] for r in self.p),{'1':33,'2':4,'0':2})
        self.assertEqual(sum(int(r['period_error']) for r in self.d),4)
        for r in self.d:
            ts=[int(r[k]) for k in ('guess','alt2','alt3') if r[k]]
            self.assertTrue(all(abs(a-b)>=45 for i,a in enumerate(ts) for b in ts[:i]))
            k=next((i+1 for i,t in enumerate(ts) if abs(t-float(r['reference']))*.21<=6),0)
            self.assertEqual(k,int(r['nearest_peak']))

    def test_strokes(self):
        for row in read(OUT/'stages.csv'):
            data=self.d if row['unit']=='direction' else self.p
            selected=[r for r in data if row['ink'] in ('all',group(int(r['left_ink']),int(r['right_ink']),int(row['threshold'])))]
            self.assertEqual(len(selected),int(row['n']))
            for s in STAGES:self.assertEqual(sum(r['stage']==s for r in selected),int(row[s]))

    def test_geometry(self):
        for r in read(OUT/'sensitivity.csv'):
            accepted=[t for t in self.d if r['ink'] in ('all',t['ink']) and abs(float(t['error']))*.21<=int(r['tolerance'])]
            self.assertEqual(len(accepted),int(r['aligned']))
            for k in ('cnn','rank','mixed','side_rank'):
                self.assertEqual(int(r[k]),sum(int(t[k])>0 for t in accepted))

    def test_numbers(self):
        a=read(OUT/'identity.csv')
        self.assertEqual([sum(int(r[k]) for r in a) for k in ['correct_id','correct_side','correct_turn_and_side','hit']],[23,17,17,17])
        for k,n in [('correct_id',12),('hit',9)]:
            self.assertEqual(len({tuple(sorted([r['src'],r['dst']])) for r in a if int(r[k])}),n)

    def test_controls(self):
        c=read(OUT/'changes.csv')
        self.assertEqual(len(c),78)
        for r in read(OUT/'signals.csv'):
            self.assertEqual(int(r['hit']),17+int(r['gain'])-int(r['loss']))
            good=[t for t in c if int(t['aligned']) and int(t[r['mode']])>0]
            self.assertEqual(len(good),int(r['hit']))
            self.assertEqual(len({tuple(sorted([t['src'],t['dst']])) for t in good}),int(r['pairs']))
