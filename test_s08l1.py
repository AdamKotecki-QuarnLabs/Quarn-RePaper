"""Regression cases from the disputed D002 page. No synthetic scans."""
import csv,gzip,unittest
import numpy as np
from context_s08l1 import OUT,ROOT,readrows,digest,classify

def load(g):
    with gzip.open(OUT/(g+'_audit.csv.gz'),'rt') as f:
        return list(csv.DictReader(f))

class AnchorAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=load('D2')+load('D3')
        cls.d002={int(r['window']):r for r in cls.rows if r['group']=='D2' and r['doc']=='D002'}

    def test_locked(self):
        for line in (OUT/'fixed.sha256').read_text().splitlines():
            sha,path=line.split()
            self.assertEqual(digest(ROOT.parent/path),sha)

    def test_reported_case(self):
        r=self.d002[736]
        self.assertEqual([int(r[k]) for k in ('seam','x','y','old_x','old_y','left_x','left_y','right_x','right_y')],
                         [27,2306,2336,-23,-9,-21,53,-28,49])
        self.assertEqual((r['status'],r['usable'],r['new_y']),('displaced','0',''))
        self.assertEqual(len(self.d002),442)
        self.assertEqual(sum(r['status']=='displaced' for r in self.d002.values()),45)

    def test_no_single_sided_target(self):
        for i in [5,7]:
            r=self.d002[i]
            self.assertEqual((r['status'],r['usable'],r['left_ok'],r['right_ok']),
                             ('unresolved','0','False','True'))
        r=self.d002[15]
        self.assertEqual((r['status'],r['new_x'],r['new_y']),('displaced','6','-43'))

    def test_every_gate(self):
        good={(s['group'],s['doc'],s['position']) for s in readrows(ROOT/'S08i/strips.csv')
              if s['next_image']=='consistent' and s['next_index_ok']=='1'}
        for r in self.rows:
            a,b=[(int(r[k+'_x']),int(r[k+'_y']),r[k+'_ok']=='True') for k in ('left','right')]
            old=np.array([int(r['old_x']),int(r['old_y'])])
            self.assertEqual(classify(a,b,old),r['status'])
            if r['usable']=='0':
                self.assertEqual((r['new_x'],r['new_y']),('',''))
                continue
            self.assertTrue(a[-1] and b[-1])
            self.assertLessEqual(max(abs(a[j]-b[j]) for j in [0,1]),2)
            self.assertGreaterEqual(float(r['overlap_score']),.65)
            self.assertIn((r['group'],r['doc'],r['seam']),good)
            self.assertEqual([int(r['new_x']),int(r['new_y'])],[round((a[j]+b[j])/2) for j in [0,1]])

    def test_no_double_count(self):
        self.assertEqual(len(set((r['group'],r['doc'],r['window']) for r in self.rows)),27070)
        for g,tot,displaced,passed,pixels in [('D2',5755,450,2042,39002),('D3',21315,4691,2090,17766)]:
            rs=[r for r in self.rows if r['group']==g]
            self.assertEqual(len(rs),tot)
            self.assertEqual(sum(r['status']=='displaced' for r in rs),displaced)
            self.assertEqual(sum(int(r['usable']) for r in rs),passed)
            self.assertEqual(sum(int(r['pixels']) for r in rs if r['usable']=='1'),pixels)
        for s in readrows(OUT/'sensitivity.csv'):
            if s['doc']=='ALL':
                self.assertEqual(int(s['pixels']),39002)

    def test_local_contact(self):
        rows=readrows(OUT/'contact.csv')
        self.assertEqual([int(r['shift']) for r in rows],[8,8,7,7,3,0])
        for r in rows:
            self.assertEqual(float(r['median'])-float(r['shift']),float(r['after_median']))
            self.assertGreaterEqual(int(r['after_min']),0)
        self.assertEqual((rows[3]['height'],rows[3]['after_min'],rows[3]['after_max']),('224','1','3'))
