"""Tests for the bank-marketing dataset quality checks."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from inspect_data import EXPECTED_COLUMNS, inspect_dataset


class DatasetQualityTests(unittest.TestCase):
    def make_frame(self):
        rows = []
        for index in range(4):
            row = {column: "sample" for column in EXPECTED_COLUMNS}
            row.update({
                "age": 30 + index,
                "duration": 100 + index,
                "campaign": 1,
                "pdays": 999,
                "previous": 0,
                "emp.var.rate": 1.1,
                "cons.price.idx": 93.9,
                "cons.conf.idx": -36.4,
                "euribor3m": 4.8,
                "nr.employed": 5191,
                "y": "yes" if index % 2 == 0 else "no",
            })
            rows.append(row)
        return pd.DataFrame(rows)

    def inspect_frame(self, frame):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bankmarketing.csv"
            frame.to_csv(path, index=False)
            return inspect_dataset(path)

    def test_valid_schema_and_target_are_reported(self):
        report = self.inspect_frame(self.make_frame())
        self.assertTrue(report["schema_valid"])
        self.assertTrue(report["target_valid"])
        self.assertEqual(report["rows"], 4)
        self.assertEqual(report["column_count"], 21)
        self.assertEqual(report["target_distribution"], {"yes": 2, "no": 2})

    def test_missing_and_extra_columns_are_reported(self):
        frame = self.make_frame().drop(columns=["education"])
        frame["unexpected"] = "value"
        report = self.inspect_frame(frame)
        self.assertFalse(report["schema_valid"])
        self.assertEqual(report["missing_columns"], ["education"])
        self.assertEqual(report["extra_columns"], ["unexpected"])

    def test_missing_values_duplicates_and_unknown_categories_are_reported(self):
        frame = self.make_frame()
        frame.loc[0, "age"] = None
        frame.loc[1, "job"] = "unknown"
        frame.loc[3] = frame.loc[2]
        report = self.inspect_frame(frame)
        self.assertEqual(report["missing_values"]["age"], 1)
        self.assertEqual(report["duplicate_rows"], 1)
        self.assertEqual(report["unknown_category_counts"]["job"], 1)

    def test_unexpected_target_labels_are_reported(self):
        frame = self.make_frame()
        frame.loc[0, "y"] = "maybe"
        report = self.inspect_frame(frame)
        self.assertFalse(report["target_valid"])
        self.assertEqual(report["invalid_target_values"], ["maybe"])

    def test_missing_target_values_make_target_invalid(self):
        frame = self.make_frame()
        frame.loc[0, "y"] = None
        report = self.inspect_frame(frame)
        self.assertFalse(report["target_valid"])
        self.assertEqual(report["missing_target_values"], 1)

    def test_unknown_category_matching_is_case_and_whitespace_insensitive(self):
        frame = self.make_frame()
        frame.loc[0, "job"] = " UNKNOWN "
        frame.loc[1, "job"] = "Unknown"
        report = self.inspect_frame(frame)
        self.assertEqual(report["unknown_category_counts"]["job"], 2)

    def test_whitespace_normalized_duplicate_headers_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate_headers.csv"
            path.write_text("job, job \nadmin,unknown\n", encoding="utf-8")
            with self.assertRaisesRegex(
                ValueError, "Duplicate column names after trimming whitespace: 'job'"
            ):
                inspect_dataset(path)

    def test_exact_duplicate_source_headers_are_rejected_before_pandas_renames_them(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate_headers.csv"
            path.write_text("job,job\nadmin,technician\n", encoding="utf-8")
            with self.assertRaisesRegex(
                ValueError, "Duplicate column names after trimming whitespace: 'job'"
            ):
                inspect_dataset(path)

    def test_utf8_bom_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bom.csv"
            self.make_frame().to_csv(path, index=False, encoding="utf-8-sig")
            report = inspect_dataset(path)
            self.assertTrue(report["schema_valid"])


if __name__ == "__main__":
    unittest.main()
