import csv
import json
from pathlib import Path
import unittest
import numpy as np
from assemble_s07 import edge_matrices
from rollback_s07b import Placement,canonical,rollback,pack
from run_s07b import stats
from control_s07b import square_votes
from veto_s07b import energy,min_change,white_frame
from reconstruct_s07b import reconstruct


class RollbackTests(unittest.TestCase):
    def test_reflections(self):
        self.assertEqual(canonical(0,0,2),canonical(0,3,1))
        self.assertEqual(canonical(1,0,2),canonical(1,1,3))
        self.assertNotEqual(canonical(0,0,2),canonical(0,1,3))

    def test_nonmutating_failure(self):
        p = Placement(3)
        self.assertIsNone(p.add((0,0,2)))
        prior = p.parts()
        self.assertEqual(p.add((0,0,4)),"collision")
        self.assertEqual(p.parts(),prior)
        self.assertEqual(p.add((0,0,3)),"face")
        self.assertEqual(p.add((1,0,2)),"offset")
        self.assertEqual(p.parts(),prior)
        self.assertIsNone(p.add((0,2,4)))

    def test_size_and_cycle(self):
        edges = [(0,0,2),(1,0,4),(1,2,6),(0,4,6),(0,2,8)]
        kept,rejected,parts = rollback(edges,5,(2,2))
        self.assertEqual(kept,edges[:-1])
        self.assertEqual(rejected,{edges[-1]:"extent"})
        self.assertEqual(list(map(len,parts)),[4,1])

    def test_face_alignment(self):
        edges = [(0,1,2),(0,5,6),(1,1,5),(1,2,6)]
        kept,removed,parts = rollback(edges,4)
        self.assertEqual(kept,edges)
        self.assertFalse(removed)
        self.assertEqual(parts,[((0,0,3),(0,1,0),(1,0,7),(1,1,4))])
        canonical_edges = {canonical(*e) for e in edges}
        self.assertEqual(square_votes(canonical_edges),canonical_edges)

    def test_wrong_group(self):
        a,b,c = (0,0,2),(0,2,4),(0,6,8)
        out = stats([a,b,c],{a,c},6)
        self.assertEqual((out["largest"],out["corrupt"],out["isolated"]),(2,1,1))

    def test_tied_and_refused(self):
        images = np.full((6,3,4),255,dtype=np.uint8)
        parts = [((0,0,i),) for i in [0,2,4]]
        self.assertEqual(pack(images,edge_matrices(images),parts,(1,3))[1],"tied")
        self.assertEqual(pack(images,edge_matrices(images),parts,(1,3),1)[1],"limit")
        with self.assertRaises(ValueError):
            reconstruct(images)
        grid,audit = reconstruct(np.full((209,2,4,4),255,dtype=np.uint8))
        self.assertIsNone(grid)
        self.assertEqual(audit["status"],"too_many")

    def test_stability_against_brute_force(self):
        for seed in range(10):
            rng = np.random.default_rng(seed)
            x = rng.integers(0,256,(12,11,7),dtype=np.uint8)
            costs,frame = edge_matrices(x),white_frame(x)
            g = (rng.permutation(6)*2+rng.integers(2,size=6)).reshape(2,3)
            base = energy(g,costs,frame)
            changes = []
            for i in range(g.size):
                h = g.copy()
                h.flat[i] ^= 1
                changes.append(energy(h,costs,frame)-base)
                for j in range(i+1,g.size):
                    for k in range(4):
                        h = g.copy()
                        h.flat[i],h.flat[j] = g.flat[j]^(k%2),g.flat[i]^(k//2)
                        changes.append(energy(h,costs,frame)-base)
            self.assertEqual(min_change(g,costs,frame),min(changes))

    def test_saved_results(self):
        base = Path(__file__).parent/"docs/S07b"
        r = json.loads((base/"results.json").read_text())
        self.assertEqual(len(r["pages"]),10)
        for row in r["pages"]:
            self.assertEqual(row["raw"]["correct"]-row["ranked"]["correct"],row["lost"])
            self.assertEqual(row["raw"]["errors"]-row["ranked"]["errors"],row["fixed"])
            self.assertEqual(sum(row["rejected"].values()),row["lost"]+row["fixed"])
        self.assertEqual(r["cumcm"]["layout"]["positions"],209)
        rows = list(csv.DictReader((base/"stability.csv").read_text().splitlines()))
        self.assertEqual(len({tuple(sorted(x["pair"].split("-"))) for x in rows}),190)
        report = json.loads((base/"stability.json").read_text())
        for method in ("primary","extra"):
            t = report["all"][method]
            self.assertEqual(sum(t.values()),190)
            for verdict in ("wrong","perfect"):
                filtered = [a for a in rows if a[method]==verdict]
                actual = sum(int(a[method+"_delta"])>0 for a in filtered)
                self.assertEqual(t["retained_"+verdict],actual)
                self.assertEqual(t["vetoed_"+verdict],len(filtered)-actual)

    def test_intervals_against_full_canvas(self):
        from blocks_s07b import block_change,moves
        for seed in range(10):
            rng = np.random.default_rng(seed)
            x = rng.integers(0,256,(24,9,7),dtype=np.uint8)
            costs,frame = edge_matrices(x),white_frame(x)
            g = (rng.permutation(12)*2+rng.integers(2,size=12)).reshape(3,4)
            base = energy(g,costs,frame)
            changes = []
            for h in (True,False):
                a = g if h else g.T
                index,flips = moves(a.shape[1],h)
                for r in range(len(a)):
                    for i,f in zip(index[1:],flips[1:]):
                        b = a.copy()
                        b[r] = a[r,i]^f
                        changes.append(energy(b if h else b.T,costs,frame)-base)
            self.assertEqual(block_change(g,x),min(changes))

    def test_end_to_end_and_stability_counts(self):
        from pairs_s07b import audit,counts,blocks
        dummy = np.full((418,4,4),255,dtype=np.uint8)
        row = audit(dummy,np.arange(0,418,2).reshape(11,19))
        self.assertEqual(row["primary"],"too_many")
        base = Path(__file__).parent/"docs/S07b"
        rows = list(csv.DictReader((base/"stability.csv").read_text().splitlines()))
        intervals = list(csv.DictReader((base/"blocks.csv").read_text().splitlines()))
        for r,q in zip(rows,intervals,strict=True):
            self.assertEqual(r["pair"],q["pair"])
            r.update(q)
            for k,v in list(r.items()):
                if k.endswith("_delta"):
                    r[k] = int(v) if v else None
        for tag in ("primary","extra"):
            for name,metric in (("blocks",blocks),("stability",counts)):
                result = json.loads((base/(name+".json")).read_text())
                self.assertEqual(result["all"][tag],metric(rows,tag))
