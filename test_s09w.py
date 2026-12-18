import json,tempfile,unittest
from pathlib import Path
from judge_s09w import read_judgments
class TestS09w(unittest.TestCase):
    def test_judgments_and_reject_wrong_accept(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);mp={str(i):{'A':['P01'],'B':['P02'],'C':['P03']} for i in range(1,25)}
            for group in range(1,4):
                rows=[dict(root=i,ranked=['A','B','C'],accept='NONE',reason='uncertain') for i in range((group-1)*8+1,group*8+1)]
                (out/f'edge1_{group}.json').write_text(json.dumps(rows))
            self.assertEqual(len(read_judgments(out,'edge',1,mp)),24)
            p=out/'edge1_1.json';rr=json.loads(p.read_text());rr[0]['accept']='B';p.write_text(json.dumps(rr))
            with self.assertRaises(ValueError):read_judgments(out,'edge',1,mp)
    def test_duplicate_rank(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);mp={str(i):{'A':['P01'],'B':['P02'],'C':['P03']} for i in range(1,25)}
            for group in range(1,4):
                rows=[dict(root=i,ranked=['A','A','C'],accept='A',reason='bad') for i in range((group-1)*8+1,group*8+1)]
                (out/f'edge1_{group}.json').write_text(json.dumps(rows))
            with self.assertRaises(ValueError):read_judgments(out,'edge',1,mp)
