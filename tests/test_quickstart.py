import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARGS = ['examples/data/tiktok-events-manager-purchase.csv', 'examples/data/shop-orders-daily.csv', '--split', '2026-11-10']


class QuickstartTest(unittest.TestCase):
    def run_fixture(self, args):
        return subprocess.run(
            [sys.executable, "-B", "examples/quickstart.py", *args],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_synthetic_fixture(self):
        result = self.run_fixture(ARGS)
        self.assertEqual(result.returncode, 0, result.stderr)
        for expected in ['2026-11-10 to 2026-11-22 | 13 matched days | 375 browser | 590 server | 605 orders | 1.60 receipts/order']:
            self.assertIn(expected, result.stdout)

    def test_missing_header(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            missing = Path(folder) / "missing.csv"
            missing.write_text("unrelated\n1\n", encoding="utf-8")
            result = self.run_fixture([str(missing), *ARGS[1:]])
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing columns", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_partial_metric_and_duplicate(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            original = ROOT / ARGS[0]
            modified = Path(folder) / original.name
            with original.open(encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                fields = reader.fieldnames
            duplicate = dict(rows[0])
            rows[0]['Server events (Events API)'] = ""
            with modified.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            result = self.run_fixture([str(modified), *ARGS[1:]])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('2026-10-24 to 2026-11-09 | 16 matched days', result.stdout)
            with modified.open("a", encoding="utf-8", newline="") as stream:
                csv.DictWriter(stream, fieldnames=fields).writerow(duplicate)
            result = self.run_fixture([str(modified), *ARGS[1:]])
            self.assertEqual(result.returncode, 2)
            self.assertIn('duplicate daily row', result.stderr)


if __name__ == "__main__":
    unittest.main()
