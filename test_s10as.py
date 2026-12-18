import unittest
import numpy as np,cv2
from scipy import fft
from generator_s10as import projection,scores_for,peak
from evaluate_s10as import union,rank_id
class TestS10as(unittest.TestCase):
    def test_projection_mask(self):
        im=np.full((100,40,4),255,'uint8');im[:10,:,3]=0;im[45:50,:,:3]=0
        a=projection(im,True,4)
        self.assertEqual(a.shape,(15,100));self.assertTrue(np.all(a[:,0:10]==0));self.assertGreater(a[0,45:50].max(),.5)
        self.assertTrue(np.all(np.isfinite(a)))
    def test_diagonal_color(self):
        im=np.full((110,80,4),255,'uint8');cv2.line(im,(0,30),(79,70),(145,0,0,255),5)
        a=projection(im[:,:40],True,4);b=projection(im[:,40:],False,4)
        R=fft.rfft(a,n=256);L=fft.rfft(b[None],n=256)
        v=scores_for(R,L,np.arange(-70,71),256,37,7,np.array([True]))
        self.assertLessEqual(abs(v['color'][1][0,0]),4)
        self.assertGreater(a[3].max(),a[5].max())
    def test_empty_and_self(self):
        a=np.zeros((15,100),'f');r=fft.rfft(a,n=256);v=scores_for(r,r[None],np.arange(-60,61),256,37,7,np.array([False]))
        self.assertFalse(np.isfinite(v['fused'][0]).any())
    def test_union(self):
        v=union([0,2,4,6],[1,8,7,10]);self.assertEqual(v,[0,2,8,4,7,10]);self.assertEqual(rank_id(v,9),3)
if __name__=='__main__':unittest.main()
