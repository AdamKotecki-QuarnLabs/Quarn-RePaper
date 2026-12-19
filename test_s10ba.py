import unittest,tempfile
from pathlib import Path
from transfer_s10ba import save,read_sealed,validate_key,root_manifest,validate_predictions,metrics
from evaluate_s10ax import sha

def pair():
    return dict(src='a',dst='b',src_turn=0,dst_turn=1,group='p1',references=[dict(gap=1,overlap=.9,dx=2.,dy=100.),dict(gap=2,overlap=.8,dx=4.,dy=102.)],mask_gap=[dict(median=0,q10=-1,q90=1),dict(median=1,q10=0,q90=3)],dx=3.,dy=101.,strict=True,review='confirmed')

class TestTransfer(unittest.TestCase):
    def test_hash_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'data.json';save(p,{'x':1});self.assertEqual(read_sealed(p),{'x':1})
            with self.assertRaises(FileExistsError):save(p,{'x':2})
            p.write_text('{}')
            with self.assertRaises(AssertionError):read_sealed(p)
    def test_valid_key(self):
        r=pair();self.assertEqual(validate_key([r],['a','b']),[r])
    def test_ref_disagreement(self):
        r=pair();r['references'][0]['dx']=30
        with self.assertRaises(AssertionError):validate_key([r],['a','b'])
    def test_duplicate_physical_pair(self):
        with self.assertRaises(AssertionError):validate_key([pair(),pair()],['a','b'])
    def test_roots_do_not_leak_partner(self):
        m=root_manifest([pair()],['a','b','c'],'abcd')
        self.assertEqual(m,{'scale':1,'pool_sha256':'abcd','roots':[0,2]})
    def test_wrong_strict_flag(self):
        r=pair();r['strict']=False
        with self.assertRaises(AssertionError):validate_key([r],['a','b'])
    def test_prediction_validation(self):
        d={'order':[2,3],'options':[(2,0,100,.9)]}
        p={'0':{'old':d,'fused':d}};validate_predictions(p,[0],['a','b','c'])
        p['0']['old']={'order':[0,2],'options':[(2,0,100,.9)]}
        with self.assertRaises(AssertionError):validate_predictions(p,[0],['a','b','c'])
    def test_pair_metrics(self):
        m={'orientation_in_pool':True,'id_in_pool':True,'match':{'rank':12,'orientation':True,'aligned':True}}
        rows=[{'pair':0,'modes':{'old':m,'fused':m}},{'pair':0,'modes':{'old':m,'fused':m}}]
        a=metrics(rows)['fused'];self.assertEqual(a['top12']['aligned'],2);self.assertEqual(a['pairs_both_directions'],1)
        self.assertEqual(a['top3']['aligned'],0)
if __name__=='__main__':unittest.main()
