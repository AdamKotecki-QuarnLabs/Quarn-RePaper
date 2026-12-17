import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from group_s08c import seam,contacts
from decide_s08c import choose,reasons,reconstruct
from run_s08c import regroup
from pool_s08c import mix,partition
from export_s08c import export
from run_s07 import N,SHAPE


class GroupTests(unittest.TestCase):
    def setUp(self):
        self.stats = dict(anchor=4,jump=5,mean=0.25,added=5,support=3)
        self.old = [((0,0,0),(0,1,2),(1,0,4),(1,1,6)),((0,0,8),),((0,0,10),)]
        self.full = [self.old[0]+((0,2,8),(1,2,10))]
        self.edges = sorted(contacts(self.full)-contacts(self.old))

    def test_limit_equal(self):
        self.assertEqual(reasons(self.stats),[])
        self.assertEqual(reasons(dict(self.stats,mean=.26,support=4)),[])
        self.assertEqual(reasons(dict(self.stats,mean=.26)),["low_agreement"])

    def test_reject_all_at_once(self):
        out,audit = choose(self.old,self.full,[(0,[0,1,2],self.edges,dict(self.stats,jump=5.1))])
        self.assertEqual(out,self.old)
        self.assertEqual(audit[0]["refused"],["abrupt_seam"])

    def test_keep_all(self):
        out,_ = choose(self.old,self.full,[(0,[0,1,2],self.edges,self.stats)])
        self.assertEqual(out,self.full)

    def test_singletons(self):
        self.assertEqual(reasons(dict(self.stats,anchor=1)),["no_base_group"])

    def test_disjoint_required(self):
        r = (0,[0,1,2],self.edges,self.stats)
        with self.assertRaises(ValueError):
            choose(self.old,self.full,[r,r])

    def test_empty_update(self):
        self.assertEqual(choose(self.old,self.old,[]),(self.old,[]))

    def test_mirrored_cost(self):
        x = np.random.default_rng(42).integers(256,size=(4,9,13),dtype=np.uint8)
        np.testing.assert_allclose(seam(x,(0,0,2)),seam(x,(0,3,1)))
        np.testing.assert_allclose(seam(x,(1,0,2)),seam(x,(1,1,3)))

    def test_abrupt(self):
        x = np.zeros((4,6,8),np.uint8)
        self.assertEqual(seam(x,(0,0,2))[0],1.)
        x[0] = 255
        self.assertEqual(seam(x,(0,0,2))[0],7.)

    def test_page_remix(self):
        a = np.arange(0,12,2).reshape(2,3)
        c = a+12
        source = np.arange(24)
        _,x,keys = regroup(source,a,c,1)
        np.testing.assert_array_equal(x[keys[0]],a)
        np.testing.assert_array_equal(x[keys[0]^1],c[:,::-1])
        np.testing.assert_array_equal(x[keys[1]],a[:,::-1]^1)
        np.testing.assert_array_equal(x[keys[1]^1],c^1)

    def test_pool_invariance(self):
        keys = np.arange(0,N*20,2).reshape(10,*SHAPE)
        order,grids = mix(keys,1,3)
        for size in (2,5):
            seen = []
            for start,idx,local in partition(grids,size):
                seen.extend(idx.tolist())
                for k,g in enumerate(local):
                    self.assertEqual(int((g<0).sum()),21)
                    np.testing.assert_array_equal(order[idx[g[g>=0]]],keys[start+k][g>=0])
            self.assertEqual(sorted(seen),list(range(len(order))))

    def test_blank_export(self):
        with TemporaryDirectory() as d:
            folder = Path(d)/"groups"
            x = np.full((6,2,10,10),255,np.uint8)
            export(x,folder)
            self.assertEqual(len(json.loads((folder/"audit.json").read_text())["parts"]),6)
            self.assertFalse(list(folder.glob("*.png")))
            with self.assertRaises(FileExistsError):
                export(x,folder)

    def test_invalid_images(self):
        for x in (np.zeros((4,4,4)), np.zeros((3,4,5),np.uint8),np.zeros((4,3,5),np.uint8)):
            with self.assertRaises(ValueError):
                reconstruct(x)
