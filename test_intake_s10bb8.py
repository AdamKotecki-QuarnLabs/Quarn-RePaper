import copy,tempfile,unittest
from pathlib import Path
from PIL import Image
from intake_s10bb8 import validate,sha
class Intake(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'pieces').mkdir()
        self.ids=['p-0123456789abcdef','p-fedcba9876543210']
        def make(n,sz,col,mode='RGB'):
            p=self.root/n;Image.new(mode,sz,col).save(p);return {'path':n,'sha256':sha(p)}
        page=make('page.png',(100,100),'white')
        scan=make('scan.png',(120,120),'black')
        (self.root/'review.txt').write_text('unit-test fixture only')
        pcs=[]
        for i,k in enumerate(self.ids):
            r=make(f'pieces/{k}.png',(20,20),(200+i,200,200,255),'RGBA')
            pcs.append(dict(r,id=k,scan_id='S',dpi=600,source_bbox=[i*30,0,20,20]))
        self.m={'schema':'repaper-intake-v1','cut':'physical_crosscut','source_kind':'raw_scan','source':'unit test','permission':'test','acquisition_description':'fictional fixture','operator':'A','reviewer':'B','review_evidence':{'path':'review.txt','sha256':sha(self.root/'review.txt')},'pages':[dict(page,id='D',split='heldout')],'scans':[dict(scan,id='S')],'pieces':pcs}
        self.k={'complete':True,'poses':[dict(id=k,page_id='D',transform=[[1,0,20*i],[0,1,0]],review_status='confirmed') for i,k in enumerate(self.ids)],'neighbors':[dict(a=self.ids[0],b=self.ids[1],review_status='confirmed')]}
    def tearDown(self):self.tmp.cleanup()
    def test_ready_no_key_leak(self):
        r=validate(self.root,self.m,self.k);self.assertEqual(r['heldout_pieces'],2)
        self.assertEqual(set(r['prediction_manifest']['pieces'][0]),{'id','path','sha256','dpi'})
    def test_preview(self):
        self.m['source_kind']='preview'
        with self.assertRaisesRegex(ValueError,'preview'):validate(self.root,self.m,self.k)
    def test_simulation(self):
        self.m['cut']='simulated'
        with self.assertRaisesRegex(ValueError,'cross-cut'):validate(self.root,self.m,self.k)
    def test_same_reviewer(self):
        self.m['reviewer']='a'
        with self.assertRaisesRegex(ValueError,'distinct'):validate(self.root,self.m,self.k)
    def test_hash(self):
        self.m['pieces'][0]['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'digest mismatch'):validate(self.root,self.m,self.k)
    def test_unreviewed(self):
        self.k['poses'][0]['review_status']='uncertain'
        with self.assertRaisesRegex(ValueError,'unreviewed pose'):validate(self.root,self.m,self.k)
    def test_missing_pose(self):
        self.k['poses'].pop()
        with self.assertRaisesRegex(ValueError,'missing or extra'):validate(self.root,self.m,self.k)
    def test_bad_transform(self):
        self.k['poses'][0]['transform']=[[-1,0,20],[0,1,0]]
        with self.assertRaisesRegex(ValueError,'similarity'):validate(self.root,self.m,self.k)
    def test_duplicate_neighbor(self):
        self.k['neighbors'].append(dict(a=self.ids[1],b=self.ids[0],review_status='confirmed'))
        with self.assertRaisesRegex(ValueError,'duplicate neighbor'):validate(self.root,self.m,self.k)
    def test_path_escape(self):
        self.m['pages'][0]['path']='../page.png'
        with self.assertRaisesRegex(ValueError,'unsafe path'):validate(self.root,self.m,self.k)
    def test_incomplete(self):
        self.k['complete']=False
        with self.assertRaisesRegex(ValueError,'complete'):validate(self.root,self.m,self.k)
if __name__=='__main__':unittest.main()
