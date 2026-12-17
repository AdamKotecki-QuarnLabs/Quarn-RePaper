import unittest
from pathlib import Path
import numpy as np
from rank_s09j import curves
from scipy import fft
from edges_s09a import read
from eval_s09i import check
OUT=Path(__file__).parent/'docs/S09j'
class S09jTests(unittest.TestCase):
    def test_fft_curve_at_zero(self):
        rng=np.random.default_rng(42)
        s=rng.normal(size=(4,15,512)).astype('f')
        m=np.ones((4,1,512),'f')
        b=tuple(fft.rfft(t,n=1024) for t in (s,s*s,m))
        result,valid=curves(b,b,0)
        dot=2*(s[0]*s[2]).sum(1)
        en=(s[0]**2+s[2]**2).sum(1)
        sim=dot[:6]/(en[:6]+[3,3,1,18,12,32])
        ink=sim[0]-.27*(en[0]-dot[0])/(en[0]+4)+.28*(sim[1]-.27*(en[1]-dot[1])/(en[1]+4))
        contour=.16*sim[3]+.42*(.65*sim[4]+.35*sim[5])
        joint=ink+contour+.30*dot[6:].sum()/(en[6:].sum()+1.5)
        np.testing.assert_allclose(result[:,2,340],[joint,contour,joint+.34*sim[2]],rtol=1e-5,atol=1e-6)
        self.assertFalse(valid[1].any())
    def test_fixed_control(self):
        key=lambda r:(r['src'],r['dst'],r['side'],r['turn'],r['lag'],r['rank'],r['side_rank'])
        # Compare reference recorded metrics (same five long/short candidates).
        d={r['mode']:r for r in read(OUT/'metrics.csv')}
        self.assertEqual((d['fixed_no_line']['hits'],d['fixed_no_line']['pairs']),('10','5'))
        self.assertEqual((d['S09i']['hits'],d['S09i']['pairs']),('23','13'))
    def test_candidate_budget(self):
        base=read(OUT.parent/'S09e/auto.csv')
        for mode in ('fixed_no_line','joint_no_line','contour_only','joint_with_line'):
            check(read(OUT/(mode+'.csv')),base)
    def test_summary_from_directions(self):
        detail=read(OUT/'directions.csv')
        for m in read(OUT/'metrics.csv'):
            rows=[r for r in detail if r['mode']==m['mode']]
            hits=[r for r in rows if r['hit']=='1']
            self.assertEqual(len(rows),78)
            self.assertEqual(len(hits),int(m['hits']))
            self.assertEqual(len({tuple(sorted((r['src'],r['dst']))) for r in hits}),int(m['pairs']))
