import csv,hashlib,json,tempfile,unittest
from pathlib import Path
import numpy as np
from PIL import Image
from shred_s09 import export,partition,contacts,verify_output,PROFILES,FIT

OUT=Path(__file__).parent/'docs/S09'
class VirtualShredder(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.image=np.random.default_rng(59).integers(0,256,(380,241,3),dtype='uint8')

    def test_round_trip(self):
        for profile in PROFILES:
            d=self.root/profile
            a=export(self.image,d,profile,150,904,angle=-1.3)
            self.assertEqual(a['visible'],380*241)
            self.assertEqual(a['changed_visible'],0)
            self.assertEqual(a['pieces'],a['visible_pieces'])
            for f in (d/'input').iterdir():
                self.assertRegex(f.name,r'^[0-9a-f]{24}\.png$')
                self.assertEqual(f.stat().st_mtime,946684800)
                with Image.open(f) as im:
                    self.assertFalse(im.info)
    def test_truth_and_observation(self):
        a,b=self.root/'damage',self.root/'scan'
        da=export(self.image,a,'micro12',100,chip=.22,missing=.12)
        db=export(self.image,b,'micro12',100,chip=.22,missing=.12,scan=True)
        for k in ('chips','missing','visible'):
            self.assertGreater(da[k],0)
            self.assertEqual(da[k],db[k])
        self.assertEqual(da['chips']+da['missing']+da['visible'],da['pixels'])
        self.assertEqual(da['changed_visible'],0)
        self.assertGreater(db['changed_visible'],0)
        for name in ['owners.npy','status.png','contacts.csv']:
            self.assertEqual((a/'private'/name).read_bytes(),(b/'private'/name).read_bytes())
    def test_empty(self):
        a=export(self.image,self.root/'all',missing=1)
        self.assertEqual(a['missing'],a['pixels'])
        self.assertEqual(a['visible_pieces'],0)
    def test_ownership(self):
        for shape in [(1,1),(3,20),(90,1),(1,60),(20,148),(194,173)]:
            z=partition(shape,'micro12',75,23,angle=3)
            self.assertTrue(np.all(z>0))
            self.assertTrue(np.array_equal(z,partition(shape,'micro12',75,23,angle=3)))
    def test_contact_count(self):
        z=partition((530,270),'darpa',155,3)
        n=sum(size for _,_,_,size in contacts(z))
        self.assertEqual(n,np.sum(z[:,1:]!=z[:,:-1])+np.sum(z[1:]!=z[:-1]))
    def test_missing_file(self):
        d=self.root/'clean'
        export(self.image,d,dpi=130)
        next((d/'input').iterdir()).unlink()
        with self.assertRaises((ValueError,KeyError)):
            verify_output(d)
    def test_pixel_change(self):
        d=self.root/'clean'
        export(self.image,d)
        f=next((d/'input').iterdir())
        a=np.array(Image.open(f))
        a[a[:,:,3]==255,0]^=1
        Image.fromarray(a).save(f)
        with self.assertRaises(ValueError):
            verify_output(d)
    def test_protocol(self):
        for line in (OUT/'locked.sha256').read_text().splitlines():
            h,f=line.split()
            self.assertEqual(hashlib.sha256((OUT.parents[1]/f).read_bytes()).hexdigest(),h)
        self.assertEqual(len(FIT['train_ids']),112)
        with (OUT/'shapes.csv').open() as f:
            ctrl={r['region'] for r in csv.DictReader(f) if r['group']=='physical'}
        self.assertEqual(len(ctrl),43)
        self.assertTrue(ctrl.isdisjoint(FIT['train_ids']))
    def test_saved_audit(self):
        with (OUT/'audit.csv').open() as f:
            records=list(csv.DictReader(f))
        self.assertEqual(len(records),12)
        for r in records:
            self.assertEqual(int(r['pixels']),sum(int(r[k]) for k in ['visible','missing','chips']))
            if r['mode']=='clean':
                self.assertEqual(r['pixels'],r['visible'])
            if r['mode']!='scan':
                self.assertEqual(int(r['changed_visible']),0)
