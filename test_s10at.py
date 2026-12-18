import unittest,numpy as np,cv2
from generator_s10as import projection
from generator_s10at import events,packed,vote_chunk
from evaluate_s10at import rrf

class TestS10at(unittest.TestCase):
    def test_empty(self):
        p=np.zeros((15,100),'f');a=events(p)
        self.assertEqual(len(a[0]),0);self.assertEqual(a[1].shape,(0,11))
        p[14]=1
        self.assertEqual(len(events(p)[0]),0)
    def test_colored_crossing(self):
        im=np.full((120,80,4),255,'uint8')
        cv2.line(im,(0,30),(79,70),(155,0,0,255),5)
        cv2.line(im,(0,90),(79,80),(0,0,150,255),5)
        a=projection(im[:,:40],True,4);b=projection(im[:,40:],False,4)
        l=events(a);r=events(b);self.assertGreaterEqual(len(l[0]),2);self.assertGreaterEqual(len(r[0]),2)
        v=vote_chunk(l,packed([r]),a[14],b[14][None],37,7,np.array([True]))
        self.assertLessEqual(abs(int(v['vote'][1][0,0])),4)
    def test_vote_shift(self):
        d=np.zeros((2,11),'f');d[1,2]=1.;w=np.ones(2,'f')
        a=(np.array([30,65],'i2'),d,w);b=(np.array([20,55],'i2'),d,w)
        m=np.ones(100,'f')
        v=vote_chunk(a,packed([b,b]),m,np.stack([m,m]),37,7,np.array([True,False]))
        self.assertEqual(int(v['vote'][1][0,0]),10)
        self.assertFalse(np.isfinite(v['vote'][0][1]).any())
    def test_rrf_unique(self):
        a=rrf([0,2,4],[1,6,5],4)
        self.assertEqual(len(a),4);self.assertEqual(len({j//2 for j in a}),4)
        self.assertEqual(a[0]//2,0)
if __name__=='__main__':unittest.main()
