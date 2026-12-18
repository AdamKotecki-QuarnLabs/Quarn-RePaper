import unittest,random
import numpy as np
from feedback_s10e import apply,valid,random_op,objective,canonical,split_probe
class FeedbackTest(unittest.TestCase):
 def test_ops(self):
  b=np.array(list(range(32))+[64]*4+list(range(32,64))+[64]*4).reshape(2,6,6)
  rng=random.Random(5)
  for kind in ('row_shift','col_shift','row_swap','col_swap','row_block_shift','col_block_shift','cross_row','cross_col'):
   for _ in range(12):
    c=apply(b,random_op(kind,2,rng),64);valid(c,64)
  self.assertTrue(np.array_equal(canonical(b),canonical(b[::-1])))
 def test_split(self):
  ids=list('abcdefgh');h=np.zeros((9,9));v=h.copy()
  for a in range(8):
   for b in range(8):
    if a//4==b//4 and a!=b:h[a,b]=1
  t={x:'mineral crystal sample' if i<4 else 'seedling plant growth' for i,x in enumerate(ids)}
  c=split_probe(ids,h,v,t);self.assertEqual({frozenset(x) for x in c},{frozenset(ids[:4]),frozenset(ids[4:])})
if __name__=='__main__':unittest.main()
