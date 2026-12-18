import unittest
from revisit_s10z import reciprocal,select,evaluate,inverse_lag
from short_s10z import key,generate as short_generate,evaluate as short_eval
class Revisit(unittest.TestCase):
    def test_reverse_lag(self):
        h=[100,100,130,130];e={3:[(1,40,.5,1)]}
        self.assertEqual(inverse_lag(0,2,10,h),40)
        self.assertTrue(reciprocal(0,2,10,e,h))
        self.assertFalse(reciprocal(0,2,30,e,h))
        self.assertFalse(reciprocal(0,2,10,{3:[(0,40,.5,1)]},h))
    def test_reopen_preserve_leader(self):
        opts=list(range(12));ev=[(False,False)]*4+[(True,True)]+[(False,False)]*7
        r=select(opts,ev,2)
        self.assertEqual(r['visited'],6);self.assertEqual(r['chosen'],4);self.assertIn(0,r['active'])
    def test_abstain(self):
        r=select(list(range(12)),[(False,False)]*12,1)
        self.assertEqual(r['visited'],12);self.assertIsNone(r['chosen']);self.assertEqual(r['fallback'],0)
    def test_no_reopen(self):
        r=select(list(range(12)),[(True,False)]+[(False,False)]*11,1)
        self.assertEqual(r['visited'],3);self.assertEqual(r['chosen'],0)
    def test_short_orientation_and_reciprocal(self):
        self.assertEqual(key(dict(src='1',dst='2',side='B',turn='0')),(0,3))
        p=short_generate({0:[2,3],3:[0]})
        self.assertEqual(p[0]['r3'],[3])
        self.assertEqual(short_eval(p,[(0,3)])['r3']['first'],1)
