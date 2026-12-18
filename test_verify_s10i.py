import unittest
import numpy as np
from verify_s10i import changes,gate_decision
from local_s10f import edge_set
class S10i(unittest.TestCase):
 def test_changes_disjoint(self):
  p=np.arange(36).reshape(1,6,6);z=p.copy();z[0,0,[0,1]]=z[0,0,[1,0]]
  a,b=changes(p,z,36);self.assertTrue(a);self.assertTrue(b);self.assertFalse(a&b)
  self.assertEqual((edge_set(p,36)-a)|b,edge_set(z,36))
 def test_veto(self):
  self.assertFalse(gate_decision(1,4,False,'IMPROVE'))
 def test_abstain_and_reject(self):
  for v in ['ABSTAIN','WORSE']:self.assertFalse(gate_decision(0,4,False,v))
 def test_positive(self):
  self.assertTrue(gate_decision(0,4,False,'IMPROVE'))
 def test_no_contact_change(self):
  self.assertFalse(gate_decision(0,0,False,'IMPROVE'))
  self.assertTrue(gate_decision(0,0,True,'ABSTAIN'))
if __name__=='__main__':unittest.main()
