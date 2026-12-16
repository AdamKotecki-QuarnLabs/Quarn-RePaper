import io
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from check_s01c import audit, split_sheet


class TestCorpus(unittest.TestCase):
    def make(self, folder, broken=False):
        path = folder / 'sample.zip'
        data = io.BytesIO()
        Image.new("RGB", (4, 9)).save(data, "JPEG")
        with ZipFile(path, 'w') as z:
            for d in ('D1', 'D2', 'D3'):
                p = f'datasets/{d}/mechanical/D007/'
                name = 'D00709].jpg' if d == 'D1' else 'D00709.jpeg'
                z.writestr(p + 'strips/' + name, data.getvalue())
                z.writestr(p.replace('mechanical', 'artificial') + 'strips/' + name, b'ignored')
                if d != 'D1':
                    mask = io.BytesIO()
                    np.save(mask, np.full((9, 3 if broken else 4), 255, dtype=np.uint8))
                    z.writestr(p + 'masks/D00709.npy', mask.getvalue())
        return path

    def test_select_and_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            groups = audit(self.make(d), d)['groups']
            self.assertEqual(groups['D1']['unusual'], ['D00709].jpg'])
            self.assertEqual(sum(r['strips'] for r in groups.values()), 3)
            self.assertEqual(sum(r['masks'] for r in groups.values()), 2)

    def test_incorrect_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            with self.assertRaisesRegex(ValueError, 'Invalid mask'):
                audit(self.make(d, broken=True), d)
            Image.new("RGB", (30, 50)).save(d / 'wrong.png')
            with self.assertRaisesRegex(ValueError, 'DARPA'):
                split_sheet(d / 'wrong.png', d)
