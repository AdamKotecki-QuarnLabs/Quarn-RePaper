import unittest,tempfile
from pathlib import Path
from PIL import Image
from verify_s10ai import proposals,decide,render
class TestS10ai(unittest.TestCase):
 def test_proposal(self):
  m={str(i):dict(order=dict(pair=dict(A=1,B=0,C=2))) for i in range(3)}
  c=[dict(plansza='0',wybor='A'),dict(plansza='1',wybor='B'),dict(plansza='2',wybor='nierozstrzygalne')]
  self.assertEqual(proposals(m,c),{'0':1})
 def test_decision(self):
  r=dict(proposed=2,order=dict(A=0,B=2))
  self.assertEqual(decide(r,'B'),2);self.assertEqual(decide(r,'A'),0)
  for c in ('żaden','nierozstrzygalne'):self.assertEqual(decide(r,c),0)
 def test_invalid(self):
  with self.assertRaises(AssertionError):decide(dict(proposed=2,order=dict(A=0,B=2)),'C')
 def test_exact_crop(self):
  with tempfile.TemporaryDirectory() as t:
   t=Path(t);a=Image.new('RGB',(90,60),'white')
   for k,c in enumerate(('red','green','blue')):a.paste(c,(k*30,38,(k+1)*30,60))
   a.save(t/'in.png');render(t/'in.png',dict(A=0,B=1,C=2),dict(A=2,B=0),t/'out.png')
   with Image.open(t/'out.png') as b:
    self.assertEqual(b.size,(60,60));self.assertEqual(b.crop((0,38,30,60)).tobytes(),a.crop((60,38,90,60)).tobytes())
    self.assertEqual(b.crop((30,38,60,60)).tobytes(),a.crop((0,38,30,60)).tobytes())
if __name__=='__main__':unittest.main()
