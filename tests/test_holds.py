import csv
import gzip
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import import_holds as source


class HoldsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = gzip.decompress(source.SOURCE.read_bytes())
        cls.result = source.build(cls.raw)

    def test_reproducible(self):
        result = self.result
        self.assertEqual(result,json.loads(source.OUTPUT.read_text()))
        self.assertEqual(len(result['branches']),22)
        self.assertEqual(len(result['titles']),5586)
        self.assertEqual(sum(len(b) for days in result['branches'].values() for d,n,b in days),47764)
        with self.assertRaises(ValueError):
            source.build(self.raw[:-1])

    def test_incomplete_or_duplicate(self):
        rows = list(csv.DictReader(io.StringIO(self.raw.decode())))[:3]
        with self.assertRaises(ValueError):
            source.extract(rows)
        with self.assertRaises(ValueError):
            source.extract(rows+rows)

    def test_sort_does_not_change_counts(self):
        data = source.extract(reversed(list(csv.DictReader(io.StringIO(self.raw.decode())))))
        for name, days in data['branches'].items():
            branch = self.result['branches'][name]
            self.assertEqual([(d,n,[r[:2] for r in items]) for d,n,items in days],
                             [(d,n,[r[:2] for r in items]) for d,n,items in branch])
