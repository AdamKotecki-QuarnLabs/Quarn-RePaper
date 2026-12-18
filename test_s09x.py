import unittest
from judge_s09x import allocate,ARMS
class TestS09x(unittest.TestCase):
    def test_budget_and_floors(self):
        ids=[f'P{i:02}' for i in range(20)];p=[[x] for x in ids[:3]]
        c={(a,b):float((i+1)*0.1) for i,a in enumerate(['anchor']+ids) for b in ids if a!=b}
        for arm in ARMS:
            opts=allocate(p,ids,c,arm);q=[sum(x[:-1]==y for x in opts) for y in p]
            self.assertEqual(len(opts),12)
            self.assertEqual(len({tuple(x) for x in opts}),12)
            self.assertTrue(all(len(x)==len(set(x)) for x in opts))
            self.assertTrue(all(n>=1 for n in q))
            if arm=='protected':self.assertGreaterEqual(q[0],6)
            if arm=='strong':self.assertEqual(q,[8,3,1])
            self.assertEqual(opts,allocate(p,ids,c,arm))
    def test_common_start_and_adverse_cost(self):
        ids=[f'P{i:02}' for i in range(20)];p=[[x] for x in ids[:3]]
        c={(a,b):float(1 if a==ids[0] else 0) for a in ['anchor']+ids for b in ids if a!=b}
        starts=[allocate([[]],ids,c,arm) for arm in ARMS]
        self.assertTrue(all(x==starts[0] for x in starts))
        for arm,minq in [('dynamic',1),('protected',6)]:
            out=allocate(p,ids,c,arm);self.assertEqual(sum(x[:-1]==p[0] for x in out),minq)
