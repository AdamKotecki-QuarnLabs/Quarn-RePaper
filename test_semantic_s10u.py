import unittest,tempfile,json
from pathlib import Path
import numpy as np
from semantic_s10u import proposals,expand,select,score,choose
from feedback_s10e import valid
class TestSemantic(unittest.TestCase):
 def setUp(self):
  self.b=np.array(list(range(32))+[64]*4+list(range(32,64))+[64]*4).reshape(2,6,6)
  self.z={k:np.zeros((65,65)) for k in ['H','V','R','P']};self.z['F']=np.zeros((65,4))
 def test_operator_budget(self):
  ps=list(proposals(self.b));self.assertEqual(len(ps),2736)
  for _,c in ps:
   if c is not None:valid(c,64)
 def test_scope_and_control(self):
  rows,count=expand([self.b]*3,self.z);self.assertEqual(count,8208);self.assertEqual(len(rows),9)
  self.assertEqual(len(select(rows)),3)
  self.assertEqual(score(self.b,self.z),0)
 def test_reject_duplicate_and_missing(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'mapping.json').write_text(json.dumps({k:{'boards':[[k],[k]]} for k in 'JKL'}))
   for ranking in [['J','J','K'],['J','K','X']]:
    (p/'q').write_text(json.dumps({'ranking':ranking}))
    with self.assertRaises(ValueError):choose(p,p/'q',p/'o')
if __name__=='__main__':unittest.main()
