"""Regression checks against frozen physical scans. No source download required."""
import gzip,hashlib,unittest,csv
from pathlib import Path
import numpy as np
from seat_s08l2 import OUT,readrows,summarize

class PhysicalGeometry(unittest.TestCase):
    def test_hashes(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,path=line.split()
            self.assertEqual(hashlib.sha256(Path(path).read_bytes()).hexdigest(),h)
        self.assertEqual(hashlib.sha256((OUT/'moves.csv.gz').read_bytes()).hexdigest(),
                         '512ecf4492b4524d3170ca529eaab68085fba1c76ccf4adf62fa2be29d018b2c')

    def test_primary(self):
        with gzip.open(OUT/'cases.csv.gz','rt') as f:
            cases=[dict(doc=p['doc'],target=int(p['target']),move=int(p['move'])) for p in csv.DictReader(f)
                   if p['height']=='224' and p['doc']!='D002']
        self.assertEqual(len(set(p['doc'] for p in cases)),19)
        r=summarize(cases,'primary',224)
        self.assertEqual({k:str(v) for k,v in r.items()},readrows(OUT/'seat.csv')[0])
        self.assertEqual((r['windows'],r['moved'],r['improved'],r['worse']),(3457,662,660,2))
        self.assertEqual((r['mae_before'],r['mae_after']),(2.60197,2.17616))

    def test_short(self):
        p=readrows(OUT/'pairs.csv')
        self.assertEqual(len(p),27)
        self.assertEqual([sum(int(r[k])<=t for r in p for k in ('joint_up','joint_down'))
                          for t in (1,5,10)],[0,10,17])

    def test_overlap(self):
        z=dict(np.load(OUT/'sides.npz'))
        i,j=np.where(z['score']>-10)
        self.assertTrue(np.all(i//2!=j//2))
        y=z['shift'][i,j]
        self.assertTrue(np.all(np.minimum(z['h'][i],y+z['h'][j])-np.maximum(0,y)>=160))
        self.assertEqual(len(set(i//2)),179)
        for f in ['lateral.csv','lateral_precheck.csv']:
            a=readrows(OUT/f)
            self.assertEqual((len(a),sum(int(p['lag_ok']) for p in a)),(39,25))
            self.assertEqual([sum(int(p['lag_ok'])*(int(p[k])<=n) for p in a
                                  for k in ('rank_left','rank_right')) for n in (1,5,10)],[2,9,12])

    def test_four(self):
        opts=readrows(OUT/'options.csv')
        self.assertEqual(len(opts),5151)
        self.assertTrue(all(len({r[k][:4] for k in ('left','right','below_left','below_right')})==4
                            and abs(int(r['lag'])-int(r['predicted']))<=8 for r in opts))
        chosen=[r for r in opts if r['rank']=='1']
        self.assertEqual(chosen,readrows(OUT/'cycles.csv'))
        self.assertEqual(len(chosen),56)
        pairs={(r['left'],r['right']):int(r['expected_y']) for r in readrows(OUT/'lateral.csv')}
        seen=[r for r in chosen if (r['left'],r['right']) in pairs]
        self.assertEqual(len(seen),1)
        r=seen[0]
        self.assertEqual((r['below_left'],r['below_right']),('R156D','R091U'))
        self.assertLessEqual(abs(pairs['R156D','R091U']-.21*int(r['lag'])),6)
        short={(p['upper'],p['lower']) for p in readrows(OUT/'pairs.csv')}
        self.assertTrue({('R064B','R156B'),('R015B','R091T')}<=short)
