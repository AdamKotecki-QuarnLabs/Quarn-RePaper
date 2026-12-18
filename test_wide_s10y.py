import unittest
import numpy as np
from wide_s10y import wide_edges,chain_pool,diverse,unique,generate
from family_s10y import family_rank,measure

class WidePhysical(unittest.TestCase):
    def test_wide_dedup_orientation(self):
        x=np.full((6,6),-np.inf);y=np.zeros((6,6),int)
        x[0,1]=99;x[0,3]=5;x[0,2]=4;x[0,4]=3;y[0,3]=7
        self.assertEqual(wide_edges(x,y)[0],[(3,7,5.,1),(4,0,3.,2)])
    def test_group_variants(self):
        e={0:[(2,0,3.,1),(4,0,2.,2)],2:[(0,0,8.,1),(6,2,2.,2)],4:[(6,5,1.,1),(2,0,.5,2)]}
        p=chain_pool(e,0,12,12)
        self.assertEqual(p[0]['ids'],[0,2,6]);self.assertEqual(len(p),3)
        f=diverse(p,2);self.assertEqual([x['ids'][1] for x in f],[2,4])
        self.assertEqual(unique(f+f),f)
    def test_protect_parent(self):
        a={'ids':[0,2,4],'score':1};b={'ids':[0,4,6],'score':5};c={'ids':[0,6,8],'score':4}
        self.assertEqual(diverse([b,c,a],3,a),[a,b,c])
    def test_partial_oracle(self):
        p={'0':[{'ids':[0,2,4],'lags':[0,0]},{'ids':[0,4,6],'lags':[0,0]}]}
        r={0:[(4,0)]}
        v=measure(p,r);self.assertEqual(v['1']['first'],0);self.assertEqual(v['3']['first'],1)
