import unittest
import numpy as np
from audit_intake_s10bb9 import appearance,project,geometry

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.ref=np.random.default_rng(42).integers(0,256,(50,50,3),dtype=np.uint8)
        self.mask=np.ones((12,12),bool)
        self.rgb=self.ref[7:19,10:22]
        self.T=[[1,0,10],[0,1,7]]
    def test_exact(self):
        r=appearance(self.rgb,self.mask,self.ref,self.T)
        self.assertEqual(r['mae'],0);self.assertAlmostEqual(r['ncc'],1)
        self.assertEqual(r['samples'],100)
    def test_shift(self):
        r=appearance(self.rgb,self.mask,self.ref,[[1,0,13],[0,1,7]])
        self.assertGreater(r['mae'],.1)
    def test_blank(self):
        a=np.full((50,50,3),255,np.uint8)
        self.assertIsNone(appearance(a[:12,:12],self.mask,a,self.T)['ncc'])
    def test_outside(self):
        self.assertEqual(appearance(self.rgb,self.mask,self.ref,[[1,0,-100],[0,1,0]])['inside_fraction'],0)
    def test_thin(self):
        self.assertIsNone(appearance(self.rgb,self.mask & False,self.ref,self.T)['mae'])
    def test_contact(self):
        a=project(self.mask,self.T);b=project(self.mask,[[1,0,22],[0,1,7]])
        r=geometry(a,b);self.assertTrue(r['contact_suggestion']);self.assertEqual(r['overlap_px'],0)
    def test_corner(self):
        a=project(self.mask,self.T);b=project(self.mask,[[1,0,22],[0,1,19]])
        self.assertFalse(geometry(a,b)['contact_suggestion'])
    def test_overlap(self):
        a=project(self.mask,self.T);b=project(self.mask,[[1,0,20],[0,1,7]])
        self.assertAlmostEqual(geometry(a,b)['overlap_fraction'],2/12)
    def test_far(self):
        self.assertIsNone(geometry(project(self.mask,self.T),project(self.mask,[[1,0,100],[0,1,0]])))
    def test_rotation(self):
        a=np.zeros((10,20),bool);a[2:6,3:8]=True
        self.assertEqual(project(a,[[0,-1,30],[1,0,10]])[1].sum(),20)
    def test_end_to_end_private_key(self):
        from test_intake_s10bb8 import Intake
        from audit_intake_s10bb9 import audit
        fixture=Intake()
        fixture.setUp()
        try:
            r=audit(fixture.root,fixture.m,fixture.k)
            self.assertEqual(len(r['poses']),2)
            self.assertEqual(r['poses'][0]['outside_fraction'],0)
            self.assertEqual(len(r['pairs']),1)
            self.assertTrue(r['pairs'][0]['declared'])
            self.assertTrue(r['pairs'][0]['contact_suggestion'])
            fixture.k['poses'][1]['transform'][0][2]=60
            r=audit(fixture.root,fixture.m,fixture.k)
            self.assertEqual(len(r['declared_without_bbox_proximity']),1)
        finally:fixture.tearDown()
