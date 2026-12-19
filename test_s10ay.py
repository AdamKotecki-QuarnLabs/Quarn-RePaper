import unittest
import numpy as np
from generator_s10ay import pack,search,unique,frozen_rerank
from evaluate_s10ax import frozen
def prof(values,ink=None):
    v=np.asarray(values,dtype='f');u=np.zeros(len(v),'f') if ink is None else np.asarray(ink,dtype='f')
    return np.stack((np.ones(len(v)),v,u,np.gradient(u))).astype('f')
class TestShortEdges(unittest.TestCase):
    def setUp(self):
        pattern=[0,2,7,5,0,9,2,3,7,0,8,2,1,7,9,1,3,8,1,4,0,9,2,7,3,0,7,2,9,0]
        self.a=prof(np.array(pattern)+90)
        self.b=prof(pattern)
        self.c=prof(np.zeros(len(pattern)))
        self.T=[self.c,self.c,self.b,self.c,self.c,self.c]
        self.colors=np.full((6,3),220,'f')
    def test_exact_shape(self):
        packed,pads=pack(self.T)
        s,x,y=search(0,[self.a]*6,self.T,packed,pads,self.colors)
        self.assertEqual(int(np.argmax(s[0])),2)
        self.assertEqual(x[0,2],0);self.assertAlmostEqual(y[0,2],91)
    def test_shift(self):
        b=prof(np.r_[9,9,9,self.b[1]])
        T=[self.c,self.c,b,self.c,self.c,self.c];packed,pads=pack(T)
        s,x,y=search(0,[self.a]*6,T,packed,pads,self.colors)
        self.assertEqual(x[0,2],-3);self.assertAlmostEqual(y[0,2],91)
    def test_exclusion(self):
        packed,pads=pack(self.T)
        s,*_=search(0,[self.a]*6,self.T,packed,pads,self.colors)
        self.assertTrue(np.all(np.isneginf(s[:,:2])))
    def test_unique(self):
        self.assertEqual(unique([(2,0,0,1),(3,0,0,.9),(4,0,0,.8)],2),[(2,0,0,1),(4,0,0,.8)])
    def test_missing_color(self):
        packed,pads=pack(self.T);self.colors[2]=np.nan
        s,*_=search(0,[self.a]*6,self.T,packed,pads,self.colors)
        self.assertTrue(np.isfinite(s[1,2]))
    def test_frozen_rerank_same_shortlist(self):
        opts=frozen_rerank(0,[2,3,4], [self.a]*6,self.T,frozen(),2)
        self.assertEqual(opts[0][0],2);self.assertEqual(len({x[0]//2 for x in opts}),len(opts))
if __name__=='__main__':unittest.main()
