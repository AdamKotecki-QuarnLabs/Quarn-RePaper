import unittest
from diagnostic_s10ah import strata,select
from diversity_s10af import pair
def g(b,j,known=False):
 return dict(ids=[0,b,4,6,j],anchor=1,known=known)
def row(i=0,positive=None):
 return dict(new=[g(2+2*i,80+2*j,j==positive) for j in range(3)])
class TestS10ah(unittest.TestCase):
 def test_strata(self):
  p={'0':row(0,0),'1':row(1,1),'2':row(2),'3':row(3,2)}
  s=strata(p,{3},lambda g:dict(new=g['known']))
  self.assertEqual([len(s[k]) for k in ('preserve','recovery','unknown')],[1,1,1])
 def test_multi_known_exclusion(self):
  r=row(1,1);r['new'][0]['known']=True
  self.assertTrue(all(not v for v in strata({'0':r},set(),lambda g:dict(new=g['known'])).values()))
 def test_unique_physical_and_no_fill(self):
  p={'0':row(0,1),'1':row(0,1),'2':row(0,1),'3':row(0),'4':row(0,0)}
  s=strata(p,set(),lambda g:dict(new=g['known']))
  m,l,c=select(s);self.assertEqual(c,dict(recovery=1,preserve=1,unknown=1));self.assertEqual(len(m),3)
  self.assertEqual(select(s),(m,l,c))
 def test_quota(self):
  p={str(i):row(i,1 if i<10 else 0 if i<20 else None) for i in range(30)}
  s=strata(p,set(),lambda g:dict(new=g['known']));m,l,c=select(s)
  self.assertEqual(c,dict(recovery=6,preserve=3,unknown=3))
  ps=[pair(g) for r in m.values() for g in r['options'] if g['known']]
  self.assertEqual(len(ps),len(set(ps)));self.assertEqual(len(m),12)
  for r in m.values():
   for order in r['order'].values():self.assertEqual(set(order.values()),{0,1,2})
if __name__=='__main__':unittest.main()
