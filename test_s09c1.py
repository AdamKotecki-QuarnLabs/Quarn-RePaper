"""One blind trial, scored without order fixes."""
import unittest,json,csv
from compare_s09c1 import judge,OUT,sha
class BlindTrial(unittest.TestCase):
    def test_partial(self):
        r=judge([3,4,1,2],[1,2,3,4],[(4,1),(3,4)])
        self.assertEqual((r['correct'],r['exact_positions'],r['longest'],r['confident_correct']),(2,0,2,1))
        self.assertEqual(r['wrong'],[[4,1]])
    def test_no_repair_or_reversing(self):
        for v in ([1,2,2],[1,2]):
            with self.assertRaises(ValueError):judge(v,[1,2,3])
        with self.assertRaises(ValueError):judge([1,2,3],[1,2,3],[[3,2]])
        self.assertEqual(judge([3,2,1],[1,2,3])['correct'],0)
    def test_evidence(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(sha(OUT.parents[1]/f),h)
        key=json.loads((OUT/'manifest.json').read_text())['position_of_label']
        self.assertEqual(len(key),28)
        with (OUT/'positions.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual([int(r['original_column']) for r in rows],key)
        self.assertTrue(all(int(r['bands'])>=2 for r in rows))
        ordered=sorted(rows,key=lambda r:float(r['reference_x']))
        self.assertEqual([int(r['original_column']) for r in ordered],list(range(1,29)))
        data=json.loads((OUT/'results.json').read_text())
        ref=[int(r['label']) for r in ordered]
        self.assertEqual(ref,data['reference'])
        answer=json.loads((OUT/'answer.json').read_text())
        self.assertEqual(sha(OUT/'response.txt'),answer['sha256'])
        self.assertEqual(judge(answer['order'],ref,answer['confident']),data['astra'])
        self.assertEqual(judge(data['repaper']['order'],ref),data['repaper'])
    def test_excerpt(self):
        import re
        t=json.loads((OUT/'transcript.json').read_text())
        s=(OUT/'response.txt').read_text()
        self.assertIn(t['title'],s)
        self.assertIn('23 września 1993',s)
        excerpts=re.findall('“(.*?)”',s)
        self.assertEqual(excerpts,[t['opening'],t['lower']])
        self.assertEqual(sum(len(x.split()) for x in excerpts),41)
