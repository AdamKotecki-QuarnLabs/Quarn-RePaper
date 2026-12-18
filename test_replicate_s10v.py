import unittest,tempfile,json
from pathlib import Path
import numpy as np
from local_control_s10v import run
from semantic_s10u import entry
class TestReplicate(unittest.TestCase):
 def test_local_control_two_rounds(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);pred=p/'prediction';pred.mkdir()
   ids=[str(i) for i in range(64)];b=np.array(list(range(32))+[64]*4+list(range(32,64))+[64]*4).reshape(2,6,6)
   z={k:np.zeros((65,65)) for k in ('H','V','R','P')};z['F']=np.zeros((65,4));z['ids']=ids;np.savez(pred/'evidence.npz',**z)
   rows=[entry(np.roll(b,i,axis=2),ids,0,122,i+1) for i in range(3)];(pred/'layouts.json').write_text(json.dumps(rows));run(p)
   for i in (1,2):
    q=json.loads((p/f'local_r{i}.json').read_text());self.assertEqual(q['budget'],8208);self.assertEqual(len(q['layouts']),3)
if __name__=='__main__':unittest.main()
