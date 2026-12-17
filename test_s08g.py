import unittest
from pathlib import Path
import numpy as np
from guard_s08g import describe,mismatch,flags,split,controls,contacts,reverse,border
from relative_s08g import adaptive
from run_s08g import audit_rim,schedule
from report_s08g import check,read,summary,EXPECTED

ROOT=Path(__file__).parent/"docs"/"S08g"


class Rim(unittest.TestCase):
    def setUp(self):
        self.x=np.full((4,40,30),255,np.uint8)

    def test_empty(self):
        self.assertEqual(flags(describe(self.x),(1,0,2)),(False,False))

    def test_invalid(self):
        for x in (self.x[:3],self.x[:,:,:10],self.x.astype(float)):
            with self.assertRaises(ValueError):
                describe(x)

    def test_back_vertical(self):
        self.x[1,-1]=212
        f=describe(self.x)
        self.assertTrue(flags(f,(1,0,2))[0])
        self.assertFalse(flags(f,(1,2,0))[0])
        self.assertTrue(flags(f,(1,1,3))[0])

    def test_back_horizontal(self):
        self.x[1,:,0]=150
        f=describe(self.x)
        self.assertTrue(flags(f,(0,0,2))[0])
        self.assertFalse(flags(f,(0,2,0))[0])
        self.assertTrue(flags(f,(0,3,1))[0])

    def test_nonblank_other_side(self):
        self.x[0,-1]=211
        self.x[1,-11]=6
        self.assertFalse(flags(describe(self.x),(1,0,2))[0])

    def test_even_gray(self):
        self.x.fill(225)
        f=describe(self.x)
        self.assertTrue(flags(f,(1,0,2))[0])
        self.assertFalse(flags(adaptive(self.x,f),(1,0,2))[0])

    def test_real_shadow(self):
        self.x.fill(230)
        self.x[2,0]=201
        f=adaptive(self.x,describe(self.x))
        self.assertTrue(flags(f,(1,0,2))[0])

    def test_perimeter(self):
        self.x[0,:,0]=110
        self.x[2,:,0]=110
        r=next(audit_rim(describe(self.x),[np.array([[0,2]])]))
        self.assertEqual((r["outer"],r["detected"],r["false_positive"]),(6,1,1))


class Tables(unittest.TestCase):
    def test_match(self):
        self.assertFalse(mismatch([4,14],[5,15,25]))

    def test_wrong_pitch(self):
        self.assertTrue(mismatch([7,17,27],[8,18]))

    def test_too_few(self):
        self.assertFalse(mismatch([7,17],[8,18]))

    def test_variable_rows(self):
        self.assertFalse(mismatch([7,17,41],[8,18]))

    def test_reverse(self):
        x=np.full((4,80,40),255,np.uint8)
        x[0,[11,31,51]]=0
        x[2,[9,29,49]]=0
        f=describe(x)
        e=(1,0,2)
        self.assertEqual(flags(f,e),(False,True))
        self.assertEqual(flags(f,e),flags(f,reverse(e)))
        x[2,0]=0
        self.assertFalse(flags(describe(x),e)[1])


class Geometry(unittest.TestCase):
    def setUp(self):
        self.parts=[((0,0,0),(0,1,2),(1,0,4),(1,1,6))]

    def test_other_path(self):
        out=split(self.parts,{(1,0,4)})
        self.assertEqual(contacts(out),contacts(self.parts))

    def test_separated(self):
        cut={(1,0,4),(1,2,6)}
        out=split(self.parts,cut)
        self.assertEqual(contacts(out),contacts(self.parts)-cut)
        self.assertEqual(sorted(len(g) for g in out),[2,2])
        self.assertEqual(sorted(t for p in out for r,c,t in p),[0,2,4,6])

    def test_flags(self):
        x=np.full((8,40,30),255,np.uint8)
        x[[0,2],-1]=215
        masks=controls(describe(x),self.parts)
        self.assertEqual(masks["both"],{(1,0,4),(1,2,6)})

    def test_disjoint(self):
        self.assertFalse(set(schedule("forms",1)) & set(schedule("forms_new",1)))

    def test_evidence(self):
        totals,sites=summary(read(ROOT/"pools.csv"))
        self.assertEqual({(r["phase"],r["data"]):r["pools"] for r in totals},EXPECTED)
        self.assertEqual(sum(r["base"] for r in sites),sum(r["cross"] for r in totals if r["method"]=="base"))
        self.assertTrue(all(r["both"]<=min(r["border"],r["table"]) for r in sites))

    def test_interrupted(self):
        with self.assertRaises(ValueError):
            check(read(ROOT/"pools.csv")[:3])
