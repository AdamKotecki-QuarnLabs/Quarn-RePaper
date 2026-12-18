import csv,tempfile,unittest
from pathlib import Path
from audit_s10b import audit

class TestAudit(unittest.TestCase):
    def test_components_and_collision(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); inv=d/'i.csv';pred=d/'p.csv'
            inv.write_text('group,id\nA,a\nA,b\nA,c\nA,d\nA,e\n')
            pred.write_text('group,from_id,direction,to_id,accepted\nA,a,RIGHT,b,1\nA,b,DOWN,c,1\nA,a,DOWN,d,1\nA,d,RIGHT,e,1\n')
            r=audit(inv,pred)['A'];self.assertEqual(r['components'],1);self.assertEqual(r['position_collisions'],1);self.assertEqual(r['inconsistent_components'],1)
            pred.write_text('group,from_id,direction,to_id,accepted\nA,a,RIGHT,b,1\nA,b,DOWN,c,1\nA,a,DOWN,d,1\nA,d,RIGHT,c,1\n')
            r=audit(inv,pred)['A'];self.assertEqual(r['components'],2);self.assertEqual(r['largest_component'],4);self.assertEqual(r['inconsistent_components'],0)
if __name__=='__main__':unittest.main()
