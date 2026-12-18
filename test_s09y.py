import unittest
from audit_s09y import validate
class TestS09y(unittest.TestCase):
    def row(self):
        return dict(id=1,seams={'A':['PASS']*3,'B':['PASS','FAIL','PASS'],'C':['PASS','UNCLEAR','PASS']},choice='A',reason='test')
    def test_valid(self):
        self.assertEqual(validate(self.row()),'A')
        r=self.row();r['choice']='NONE';self.assertEqual(validate(r),'NONE')
    def test_no_accept_unclear_or_competing(self):
        for v in ['B','C']:
            r=self.row();r['choice']=v
            with self.assertRaises(ValueError):validate(r)
        r=self.row();r['seams']['B']=['PASS']*3
        with self.assertRaises(ValueError):validate(r)
    def test_invalid_grade_or_count(self):
        r=self.row();r['seams']['A']=['PASS']*2
        with self.assertRaises(ValueError):validate(r)
        r=self.row();r['seams']['A']=['PASS','BAD','PASS']
        with self.assertRaises(ValueError):validate(r)
