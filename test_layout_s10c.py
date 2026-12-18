import tempfile,unittest,json,random
from pathlib import Path
from physical_s10a import plan
from evaluate_s10c import evaluate
class LayoutScore(unittest.TestCase):
 def test_perfect_and_consensus(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);rows=plan(p,random.Random(55));data=[]
   for g in 'ABC':
    sheets=sorted({x['sheet'] for x in rows if x['group']==g})
    boards=[]
    for s in sheets:
     by={(x['row'],x['col']):x['id'] if x['present'] else None for x in rows if x['sheet']==s}
     boards.append([[by[y,x] for x in range(1,7)] for y in range(1,7)])
    for arm,k in [(1,1),(3,1),(3,2),(3,3)]:data.append(dict(group=g,arm=arm,rank=k,objective=0,boards=boards))
   f=p/'layouts.json';f.write_text(json.dumps(data))
   r=evaluate(p/'PRIVATE_key.csv',f)
   self.assertTrue(all(x['precision']==1 and x['recall']==1 for x in r['layouts']))
   self.assertTrue(all(x['exact_positions']==x['pieces'] for x in r['layouts']))
   self.assertTrue(all(x['correct']==x['true_pairs'] for x in r['consensus'].values()))
   data[0]['boards'][0][0][0]=data[0]['boards'][0][0][1]
   f.write_text(json.dumps(data))
   with self.assertRaises(ValueError):evaluate(p/'PRIVATE_key.csv',f)
if __name__=='__main__':unittest.main()
