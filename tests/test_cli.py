from __future__ import annotations
import json
import sys
import tempfile
import shutil
import unittest
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import binpack

def orion_open_fixture_result(result_path):
    return open(result_path, 'w', encoding='utf-8', newline='')

def orion_open_fixture_result_(result_path):
    return open(result_path, 'w', encoding='utf-8')

class TestBinPack(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.items_path = self.tmp_dir / 'items.csv'
        self.container_path = self.tmp_dir / 'container.json'
        self.report_path = self.tmp_dir / 'report.json'

    def tearDown(self):
        shutil.rmtree(self.tmp_dir)

    def write_items(self, rows):
        with orion_open_fixture_result(self.items_path) as f:
            f.write('item_id,weight_kg,volume_l,length_cm,width_cm,height_cm\n')
            for row in rows:
                f.write(','.join(map(str, row)) + '\n')

    def write_container(self, limits):
        with orion_open_fixture_result_(self.container_path) as f:
            json.dump(limits, f)

    def test_single_container(self):
        rows = [('id1', 1, 1, 10, 10, 10), ('id2', 1, 1, 10, 10, 10), ('id3', 1, 1, 10, 10, 10)]
        limits = {'max_weight_kg': 5, 'max_volume_l': 5, 'max_length_cm': 20, 'max_width_cm': 20, 'max_height_cm': 20}
        self.write_items(rows)
        self.write_container(limits)
        out = StringIO()
        err = StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                binpack.main([str(self.items_path), str(self.container_path)])
            except SystemExit as e:
                self.assertEqual(e.code, 0)
        output = out.getvalue()
        self.assertIn('Container ID | Items | Total Weight (kg) | Total Volume (l) | Tightest Dimension (cm)', output)
        self.assertIn('1 | id1,id2,id3 | 3.00 | 3.00 | 10.00', output)

    def test_multiple_containers(self):
        rows = [('id1', 2, 2, 10, 10, 10), ('id2', 2, 2, 10, 10, 10), ('id3', 2, 2, 10, 10, 10), ('id4', 2, 2, 10, 10, 10)]
        limits = {'max_weight_kg': 5, 'max_volume_l': 5, 'max_length_cm': 20, 'max_width_cm': 20, 'max_height_cm': 20}
        self.write_items(rows)
        self.write_container(limits)
        out = StringIO()
        err = StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                binpack.main([str(self.items_path), str(self.container_path)])
            except SystemExit as e:
                self.assertEqual(e.code, 0)
        output = out.getvalue()
        self.assertIn('1 | id1,id2 | 4.00 | 4.00 | 10.00', output)
        self.assertIn('2 | id3,id4 | 4.00 | 4.00 | 10.00', output)

    def test_item_too_large(self):
        rows = [('id1', 10, 1, 10, 10, 10)]
        limits = {'max_weight_kg': 5, 'max_volume_l': 5, 'max_length_cm': 20, 'max_width_cm': 20, 'max_height_cm': 20}
        self.write_items(rows)
        self.write_container(limits)
        err = StringIO()
        with redirect_stderr(err):
            with self.assertRaises(SystemExit) as cm:
                binpack.main([str(self.items_path), str(self.container_path)])
        self.assertEqual(cm.exception.code, 1)
        self.assertIn('Error: item id1 exceeds container limits.', err.getvalue())

    def test_report(self):
        rows = [('id1', 1, 1, 10, 10, 10), ('id2', 1, 1, 10, 10, 10)]
        limits = {'max_weight_kg': 5, 'max_volume_l': 5, 'max_length_cm': 20, 'max_width_cm': 20, 'max_height_cm': 20}
        self.write_items(rows)
        self.write_container(limits)
        out = StringIO()
        err = StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                binpack.main([str(self.items_path), str(self.container_path), '--report', str(self.report_path)])
            except SystemExit as e:
                self.assertEqual(e.code, 0)
        self.assertTrue(self.report_path.exists())
        with self.report_path.open(encoding='utf-8') as f:
            report = json.load(f)
        self.assertIn('containers', report)
        self.assertEqual(report['summary']['total_containers'], 1)
        self.assertAlmostEqual(report['summary']['weight_utilization_percent'], 40.0)
        self.assertAlmostEqual(report['summary']['volume_utilization_percent'], 40.0)
if __name__ == '__main__':
    unittest.main()
