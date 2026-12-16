import csv
import json
import unittest
import numpy as np
from ocr_s06 import signals, patch, bands, WIDTH, PAD, SIZE
from run_s06 import ROOT, evidence, needed, rank, summarize


def word(t,left=77,width=29,confidence=75):
    return f"5\t1\t1\t1\t1\t1\t{left}\t5\t{width}\t20\t{confidence}\t{t}"


class OCRTests(unittest.TestCase):
    def test_numeric_and_blank(self):
        self.assertEqual(signals("",set()),[0,0,0,0])
        self.assertEqual(signals(word("1200"),set()),[1,.5,0,0])
        self.assertEqual(signals(word("A"),set()),[0,0,0,0])
        self.assertEqual(signals(word("text",confidence=-1),set()),[0,0,0,0])

    def test_seam(self):
        self.assertEqual(signals(word("text",88,8),{"text"}),[1,.5,1,.5])
        self.assertEqual(signals(word("text",89,8),{"text"}),[0,0,0,0])
        self.assertEqual(signals(word("text",88,7),{"text"}),[0,0,0,0])
        self.assertEqual(signals(word("text",0,10),{"text"}),[0,0,0,0])

    def test_language(self):
        inp = word("QabcdefghZ",confidence=0)+"\n"+word("unused",confidence=100)
        self.assertEqual(signals(inp,{"abcdefgh"}),[2,0,2,0])

    def test_sides(self):
        tiles = np.zeros((2,2,SIZE*4,WIDTH),np.uint8)
        tiles[0,1,:SIZE*2],tiles[0,1,SIZE*2:] = 10,20
        tiles[1,0,:SIZE*2],tiles[1,0,SIZE*2:] = 30,40
        for direction,left,right in [(0,10,40),(1,20,30)]:
            a = patch(tiles,direction,0,1)
            self.assertTrue((a[:PAD]==255).all())
            self.assertTrue((a[PAD:-PAD,PAD:PAD+WIDTH]==left).all())
            self.assertTrue((a[PAD:-PAD,PAD+WIDTH:-PAD]==right).all())

    def test_mask(self):
        mask = np.zeros((1000,90),bool)
        mask[:,3:42] = True
        img = np.tile(np.arange(90,dtype=np.uint8),(1000,1))
        a = bands(mask,img)
        self.assertEqual(a.shape,(2,800,80))
        self.assertTrue((a[0,:,38:]==255).all())
        self.assertEqual(int(a[0,0,0]),4)
        self.assertEqual(int(a[1,0,-1]),40)

    def test_cutoff_and_ties(self):
        self.assertEqual(needed(np.array([0,1,1,0]),2),1)
        self.assertEqual(needed(np.array([0,1,1,0]),0),0)
        self.assertEqual(rank(np.array([1.,2.,2.])).tolist(),[1,2,0])

    def test_wrong_record(self):
        s = np.zeros((2,32,32))
        for a in s:
            np.fill_diagonal(a,-np.inf)
        with self.assertRaises(ValueError):
            evidence(s,np.zeros((100,7)))

    def test_records(self):
        src = ROOT/"S06"
        results = json.loads((src/"results.json").read_text())
        self.assertEqual(len(json.loads((src/"hashes.json").read_text())),120)
        for g in ("D2","D3"):
            with open(src/(g+".csv")) as f:
                rows = list(csv.DictReader(f))
            for k,v in results[g]["totals"].items():
                self.assertEqual(sum(int(r[k]) for r in rows),v)
            for row in rows:
                r = {k:int(v) for k,v in row.items() if k not in ("group","page")}
                self.assertLessEqual(r["lex_read"],r["read"])
                self.assertLessEqual(r["read"],r["geo"])
                self.assertEqual(r["n90"],r["n"]*9//10)
                for key in ("ocr","lex"):
                    self.assertEqual(r[key]-r["base"],r[key+"_gained"]-r[key+"_lost"])
                    self.assertLessEqual(r[key],r["n"])
                    self.assertLessEqual(r[key+"_90"],r["n90"])
