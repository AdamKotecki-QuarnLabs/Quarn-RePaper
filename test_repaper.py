import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from PIL import Image
from repaper import MODES, contacts, generate, k95, partition, verify


def oracle(truth, side):
    rank = defaultdict(list)
    for a, b, d, _ in truth["contacts"]:
        if side == d:
            rank[a].append(b)
    return rank


class TestRePaper(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "case"
        self.page = Image.frombytes("L", (23, 31), bytes(i % 251 for i in range(713)))

    def make(self, mode="grid", seed=3):
        return generate([self.page], self.path, 5, 6, mode, seed)

    def test_roundtrip(self):
        for mode in MODES:
            target = self.root / mode
            generate([self.page, self.page.rotate(180)], target, 5, 6, mode)
            for i, restored in enumerate(verify(target)):
                self.assertEqual(restored.tobytes(), self.page.rotate(180*i).convert("RGB").tobytes())

    def test_contact_oracle(self):
        # Independent pixel raster check, including thin and uneven boxes.
        for mode in MODES:
            for w,h,c,r in [(17,19,6,5),(5,8,5,4),(1,2,1,1)]:
                g = partition(w,h,c,r,mode)
                owner = {}
                for col in g:
                    for box in col:
                        for x in range(box[0],box[2]):
                            for y in range(box[1],box[3]):
                                self.assertNotIn((x,y),owner)
                                owner[x,y] = box
                self.assertEqual(len(owner), w*h)
                expected = defaultdict(int)
                for (x,y),a in owner.items():
                    for dx,dy,d in [(1,0,"right"),(0,1,"down")]:
                        b = owner.get((x+dx,y+dy),a)
                        if b != a:
                            expected[a,b,d] += 1
                self.assertCountEqual(list(contacts(g)), [(*key,n) for key,n in expected.items()])

    def test_k95_staggered(self):
        t = self.make("staggered")
        self.assertEqual(k95(t,oracle(t,"right"),"right"), {0:2})
        self.assertEqual(k95(t,oracle(t,"down"),"down"), {0:1})
        self.assertEqual(k95(t,{},"down"), {0:None})

    def test_k95_threshold(self):
        t = generate([self.page], self.path, 21, 1, "strips")
        rank = oracle(t,"right")
        rank.popitem()
        self.assertEqual(k95(t,rank,"right"), {0:1})
        rank.popitem()
        self.assertEqual(k95(t,rank,"right"), {0:None})
        self.assertEqual(k95(t,{},"down"), {})

    def test_invalid_predictions(self):
        t = self.make()
        a,b = list(t["pieces"])[:2]
        for options in [[a],[b,b],["missing"]]:
            with self.assertRaises(ValueError):
                k95(t,{a:options},"right")

    def test_blank_control(self):
        t = generate([Image.new("RGB",(50,60),"white")], self.path, 5, 6)
        files = list((self.path/"input").iterdir())
        self.assertEqual(len(files), 30)
        self.assertEqual(len({f.read_bytes() for f in files}), 1)
        self.assertTrue(all(f.suffix == ".png" for f in files))

    def test_seed(self):
        t = self.make()
        for seed in [3,4]:
            u = generate([self.page], self.root / str(seed), 5, 6, seed=seed)
            self.assertEqual(t==u,seed==3)

    def test_corruption(self):
        self.make()
        path = next((self.path/"input").glob("*.png"))
        with Image.open(path) as im:
            bad = Image.new("RGB",im.size,"red")
        bad.save(path)
        with self.assertRaises(ValueError):
            verify(self.path)

    def test_no_overwrite(self):
        self.make()
        with self.assertRaises(FileExistsError):
            self.make()

    def test_invalid_grid(self):
        for args in [(3,6,0,1,"grid"),(1,4,1,3,"staggered"),(6,4,1,1,"bad")]:
            with self.assertRaises(ValueError):
                partition(*args)


if __name__ == "__main__":
    unittest.main()
