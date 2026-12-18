import unittest,tempfile,csv,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from evaluate_s10ar import evaluate
import search_s10ar,matrix_s10ar

class TestS10ar(unittest.TestCase):
    def test_exact_matrix(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'pieces').mkdir();rows=[];rng=np.random.default_rng(16)
            for i,h in enumerate((60,100,170,269)):
                a=np.full((h,45,4),255,'uint8');a[:,:,:3]=rng.integers(10,255,a[:,:,:3].shape,dtype='uint8')
                id=f'P4-T-{i}';f=p/'pieces'/f'{id}.png';Image.fromarray(a).save(f)
                rows.append(dict(id=id,review=0,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
            with (p/'pieces.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
            saved=tuple(getattr(search_s10ar.search,k) for k in ('MIN_ROWS','SEP','MARGIN','TOLERANCE'))
            try:
                search_s10ar.generate(p,p/'serial');matrix_s10ar.generate(p,p/'parallel',1)
                with np.load(p/'serial/matrix.npz') as a,np.load(p/'parallel/matrix.npz') as b:
                    for k in ('ids','S','D'):np.testing.assert_array_equal(a[k],b[k])
                matrix_s10ar.generate(p,p/'parallel',1)
                self.assertTrue(np.load(p/'parallel/done.npy').all())
            finally:
                for k,v in zip(('MIN_ROWS','SEP','MARGIN','TOLERANCE'),saved):setattr(search_s10ar.search,k,v)
    def test_direction_lag(self):
        ids=['a','b'];key=[dict(src='a',src_turn=0,dst='b',dst_turn=0,lag=5)]
        r=evaluate(ids,{'baseline':[[dict(j=2,lag=5)],[],[],[dict(j=1,lag=15)]]},key,{'a':50,'b':60})
        self.assertEqual(r['metrics']['baseline']['1']['aligned'],2);self.assertEqual(r['metrics']['baseline']['1']['pairs_both'],1)
        self.assertEqual(r['directions'],2)
if __name__=='__main__':unittest.main()
