import tempfile, unittest, random
from pathlib import Path
from PIL import Image,ImageDraw
from physical_s10a import *

class PhysicalHarness(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        plan(self.root,random.Random(11)); self.key=self.root/'PRIVATE_key.csv'
        self.rows=load_key(self.key); self.pred=self.root/'p.csv'
    def tearDown(self): self.temp.cleanup()
    def test_plan(self):
        self.assertEqual(len(self.rows),144)
        self.assertEqual(sum(r['present']=='1' for r in self.rows),132)
        self.assertEqual(len({r['tray'] for r in self.rows if r['present']=='1'}),12)
    def test_perfect_and_empty(self):
        at={(r['sheet'],int(r['row']),int(r['col'])):r for r in self.rows if r['present']=='1'}
        pred=[]
        for (s,y,x),r in at.items():
            for d,(dy,dx) in DIRECTIONS.items():
                b=at.get((s,y+dy,x+dx))
                if b: pred.append(dict(group=r['group'],from_id=r['id'],direction=d,to_id=b['id'],rank=1,accepted=1))
        write_csv(self.pred,PRED,pred)
        result=score(self.key,self.pred)['overall']
        self.assertEqual(result['precision'],1); self.assertEqual(result['recall'],1)
        self.assertEqual(result['top3'],result['true_directed'])
        write_csv(self.pred,PRED,[])
        result=score(self.key,self.pred)['overall']
        self.assertEqual(result['recall'],0);self.assertIsNone(result['precision'])
    def test_false_missing_and_outer(self):
        a=next(r for r in self.rows if r['sheet']=='A' and r['row']=='1' and r['col']=='1')
        b=next(r for r in self.rows if r['sheet']=='A' and r['row']=='6' and r['col']=='6')
        write_csv(self.pred,PRED,[dict(group='A',from_id=a['id'],direction='UP',to_id=b['id'],rank=1,accepted=1)])
        result=score(self.key,self.pred)['A'];self.assertEqual(result['false_outer'],2);self.assertEqual(result['false_accepted'],2)
        missing=next(r for r in self.rows if r['sheet']=='B' and r['present']=='0')
        at={(int(r['row']),int(r['col'])):r for r in self.rows if r['sheet']=='B' and r['present']=='1'}
        found=False
        for d,(dy,dx) in DIRECTIONS.items():
            a=at.get((int(missing['row'])-dy,int(missing['col'])-dx))
            if a:
                b=next(r for r in at.values() if r!=a)
                write_csv(self.pred,PRED,[dict(group='B',from_id=a['id'],direction=d,to_id=b['id'],rank=1,accepted=1)])
                self.assertGreaterEqual(score(self.key,self.pred)['B']['false_missing'],1);found=True;break
        self.assertTrue(found)
    def test_import_synthetic(self):
        scans=self.root/'scans'; scans.mkdir(); dpi=150
        for tray in ('A01','A02','A03'):
            im=Image.new('RGB',(round(210*dpi/25.4),round(297*dpi/25.4)), 'black')
            draw=ImageDraw.Draw(im)
            for slot in range(1,13):
                x0,y0,x1,y1=slot_box(slot,dpi); x=(x0+x1)//2;y=(y0+y1)//2
                dx=round(15*dpi/25.4);dy=round(20*dpi/25.4)
                draw.rectangle((x-dx,y-dy,x+dx,y+dy),fill='white')
                draw.text((x-10,y-10),'test',fill='black')
            im.save(scans/f'{tray}.png')
        blind=self.root/'blind'
        self.assertEqual(prepare(self.key,scans,blind,dpi,'A'),36)
        inv=read_csv(blind/'inventory.csv');self.assertEqual(len(inv),36)
        self.assertEqual(set(inv[0]),{'group','id','image','mask'})
        self.assertEqual(len(list(blind.glob('*.png'))),72)
        im=Image.open(scans/'A01.png');draw=ImageDraw.Draw(im);draw.rectangle(slot_box(1,dpi),fill='black');im.save(scans/'A01.png')
        with self.assertRaises(ValueError): prepare(self.key,scans,self.root/'bad',dpi,'A')
        self.assertFalse((self.root/'bad').exists())
    def test_conflict(self):
        ids=[r['id'] for r in self.rows if r['sheet']=='A']
        write_csv(self.pred,PRED,[dict(group='A',from_id=ids[0],direction='RIGHT',to_id=i,rank=k,accepted=1) for k,i in enumerate(ids[1:3],1)])
        with self.assertRaises(ValueError): score(self.key,self.pred)

if __name__=='__main__': unittest.main()
