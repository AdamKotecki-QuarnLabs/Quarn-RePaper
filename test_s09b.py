"""Checks on stored empirical results and local digital geometry only."""
import unittest,hashlib,json
import numpy as np
from model_s09b import OUT,features,select,disturb,net,SEEDS,MODES,torch
from edges_s09a import read
from tray_s09b import cv,DICT,CENTERS,register,segment,matches

class PhysicalAblation(unittest.TestCase):
    def test_hashes(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest(),h)
    def test_windows(self):
        rows=read(OUT/'ranks.csv')
        base=read(OUT.parent/'S09a/d3_ranks.csv')
        keys=['doc','pos','y','choices']
        self.assertEqual([[r[k] for k in keys] for r in rows],[[r[k] for k in keys] for r in base])
        self.assertEqual(len(rows),1045)
        self.assertEqual(len({r['doc'] for r in rows}),86)
        for t in read(OUT/'metrics.csv'):
            a=np.array([[int(r[f"{t['condition']}_{t['mode']}_{s}"]) for r in rows] for s in SEEDS])
            self.assertTrue(np.all((a>=1)&(a<=np.array([int(r['choices']) for r in rows]))))
            self.assertAlmostEqual(float(t['first_pct']),100*(a==1).mean(),places=3)
            self.assertAlmostEqual(float(t['top5_pct']),100*(a<=5).mean(),places=3)
        for r in rows:
            for s in SEEDS:
                self.assertEqual(r[f'clean_shape_{s}'],r[f'shuffle_shape_{s}'])
    def test_ablation_and_weights(self):
        rng=np.random.default_rng(242)
        a,b=rng.normal(size=(2,6,4,59)).astype('f')
        f=features(a,b)
        c=b.copy()
        c[:,0]*=3
        self.assertTrue(torch.equal(select(f,'ink'),select(features(a,c),'ink')))
        c=b.copy()
        c[:,1:]*=3
        self.assertTrue(torch.equal(select(f,'shape'),select(features(a,c),'shape')))
        with np.load(OUT/'weights.npz',allow_pickle=False) as w:
            for tag in MODES:
                for s in SEEDS:
                    m=net()
                    m.load_state_dict({k:torch.from_numpy(w[f'{s}_{tag}_{k}']) for k in m.state_dict()})
                    self.assertTrue(torch.isfinite(m(select(f,tag))).all())

class TwoFaces(unittest.TestCase):
    def test_template(self):
        for face,offset in [('A',0),('B',8)]:
            p=np.full((2970,2100,3),255,'uint8')
            for i,(x,y) in enumerate(CENTERS):
                l,t=int(10*x-70),int(10*y-70)
                p[t:t+140,l:l+140]=cv.aruco.generateImageMarker(DICT,i+offset,140)[:,:,None]
            crop,info=register(cv.rotate(p,cv.ROTATE_90_CLOCKWISE),face,10)
            self.assertEqual(crop.shape,(2370,1600,3))
            self.assertEqual(len(info['ids']),8)
            self.assertLess(info['max_error_mm'],.1)
            with self.assertRaises(ValueError):
                register(p,'B' if face=='A' else 'A')
    def test_conflict_and_rejection(self):
        img=np.full((240,320,3),[200,85,5],dtype='uint8')
        img[40:180,90:125]=255
        img[40:180,148:183]=255
        def pair(b):
            x,p,_=segment(img,10)
            y,q,_=segment(b,10)
            return [r['decision'] for r in matches(x,p,y,q,10) if r['a']]
        self.assertEqual(pair(img),['candidate']*2)
        b=img.copy()
        b[50:100,100:160]=255
        self.assertEqual(pair(b),['ambiguous']*2)
        self.assertEqual(pair(np.roll(img,4,axis=1)),['review_alignment']*2)
        self.assertEqual(pair(np.roll(img,10,axis=1)),['shift_or_shape']*2)
        with self.assertRaises(ValueError):
            segment(np.full_like(img,255),10)
    def test_projection(self):
        rows={r['case']:r for r in json.loads((OUT/'tray.json').read_text())}
        self.assertEqual(rows['fixed']['right'],48)
        for key in ['lost','slip','repeat']:
            self.assertEqual(rows[key]['unresolved_A'],6)
        self.assertEqual(rows['parallel']['wrong'],0)
        self.assertEqual(rows['cycle']['right'],2)

    def test_readable_back_and_mirrored_coordinates(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from tray_s09b import run
        with TemporaryDirectory() as d:
            root=Path(d)
            front=np.full((240,320,3),[200,85,5],dtype='uint8')
            front[50:190,60:150]=255
            back=cv.flip(front,1)
            cv.putText(back,'R',(175,110),cv.FONT_HERSHEY_SIMPLEX,1.5,(0,0,0),3)
            for tag,im in [('A',front),('B',back)]:
                self.assertTrue(cv.imwrite(str(root/(tag+'.png')),im))
            out=root/'result'
            with patch('tray_s09b.register',side_effect=lambda im,*args:(im,{})):
                result=run(root/'A.png',root/'B.png',out,10,root/'A.png')
            self.assertEqual(result['candidates'],1)
            np.testing.assert_array_equal(cv.imread(str(out/'B_0001.png')),back[50:190,170:260])
            np.testing.assert_array_equal(cv.imread(str(out/'B_overlay_only.png')),cv.flip(back,1))
