"""Exercise the independent oracle on altered versions of otherwise valid results."""

import csv
import shutil
import tempfile
import unittest
from pathlib import Path

from study.reference import ROOT, verify


class ReferenceTest(unittest.TestCase):
    def test_modified_tables_are_rejected(self):
        cases = (
            ("tuning", "selected", "0", "selected"),
            ("predictions", "absolute_error", "nan", "absolute_error"),
            ("effects", "mean", "0.25", "mean"),
            ("metrics", "site_mae", "0.9", "site_mae"),
            ("site-comparison", "site", "999", "missing"),
        )
        for table, field, replacement, message in cases:
            with self.subTest(table=table), tempfile.TemporaryDirectory() as folder:
                result_dir = Path(folder) / "results"
                shutil.copytree(ROOT / "results", result_dir)
                path = result_dir / f"{table}.csv"
                with path.open(newline="", encoding="utf8") as stream:
                    reader = csv.DictReader(stream)
                    fields = reader.fieldnames
                    rows = list(reader)
                if field == "selected":
                    row = next(row for row in rows if row[field] == "1")
                else:
                    row = rows[0]
                row[field] = replacement
                with path.open("w", newline="", encoding="utf8") as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    writer.writerows(rows)
                with self.assertRaisesRegex(ValueError, message):
                    verify(ROOT / "data/classes.csv", result_dir)
