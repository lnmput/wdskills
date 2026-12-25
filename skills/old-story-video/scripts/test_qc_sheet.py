import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from drawing_budget import digest
from qc_sheet import detail_crop, make_qc_sheet


class TestQC(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.out = root/'qc.jpg'
        self.ledger = root/'预算.json'
        self.paths = [root/f'{i:02}.png' for i in range(9)]
        for i, path in enumerate(self.paths):
            im = Image.linear_gradient('L').resize((432, 768))
            im.putpixel((0,0), i)
            im.save(path)

    def test_sizes(self):
        for n, size in [(4, (448,800)), (8, (896,800))]:
            make_qc_sheet(self.out, self.paths[:n])
            with Image.open(self.out) as im:
                self.assertEqual(im.size, size)
        with self.assertRaisesRegex(ValueError, '最多'):
            make_qc_sheet(self.out, self.paths)

    def test_detail(self):
        im = Image.new('RGB', (500,700))
        im.putpixel((499,699), (255,0,0))
        crop = detail_crop(im, 1, 1)
        self.assertEqual(crop.size, (384,384))
        self.assertEqual(crop.getpixel((383,383)), (255,0,0))
        with self.assertRaises(ValueError):
            detail_crop(im, -.1, 0)

    def test_skip(self):
        a,b,c = self.paths[:3]
        rows = [dict(image=p.name, sha256=digest(p), state=s)
                for p,s in [(a,'pass'),(b,'excluded')]]
        self.ledger.write_text(json.dumps(dict(requests=rows)))
        self.assertIsNone(make_qc_sheet(self.out, [a,b], ledger=self.ledger))
        self.assertFalse(self.out.exists())
        make_qc_sheet(self.out, [a,b,c,c], ledger=self.ledger)
        with Image.open(self.out) as im:
            self.assertEqual(im.size, (224,400))
        a.write_bytes(c.read_bytes())
        with self.assertRaisesRegex(ValueError, '替换'):
            make_qc_sheet(self.out, [a], ledger=self.ledger)

    def test_invalid(self):
        a = self.paths[0]
        Image.new('RGB', (432,768)).save(a)
        with self.assertRaisesRegex(ValueError, '全黑'):
            make_qc_sheet(self.out, [a])
        a.write_bytes(b'bad')
        with self.assertRaises(OSError):
            make_qc_sheet(self.out, [a])
